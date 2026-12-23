#!/usr/bin/env python3
"""The save-and-carry-on nudge: tells the agent when a conversation has grown long, so it saves its hand-off before the
chat compacts itself, and hands the note back afterwards.

Claude Code runs it from hooks in .claude/settings.json. After each tool call (PostToolUse) and when the agent finishes
an answer (Stop; a UserPromptSubmit hook can run it too), it works out how big the conversation is from
the newest main-thread assistant message in the session's log, and when the size passes a mark it hasn't nudged for
yet, prints the nudge for Claude Code to hand the agent. At most repeat_most nudges come before each compact: the ones
in the middle only if the chat hasn't saved since the last (a commit with "Carry on from <path>" in its message), the
last one always. After a compact (SessionStart, source "compact") it hands the chat the note it saved, and the nudges
start again. Before a sub-agent's own compact (PreCompact) it holds it back until agent_compact_at, so its own nudges
come first. Where the chat compacts is Claude Code's own setting, autoCompactWindow in .claude/settings.json. What the agent then does is in the handoff skill (skills/handoff/SKILL.md).

A sub-agent gets nudges of its own, at later marks than the main chat's, since a
long agent's work loses detail the same way and its report has to fit back into the chat. Inside one, the hook input carries `agent_id`, and after each
of its tool calls the script measures that sub-agent's own conversation, from its own log:
`agent_transcript_path` if the input gives it, or else the log Claude Code keeps beside the
main transcript, <dir>/<session>/subagents/agent-<agent_id>.jsonl for <dir>/<session>.jsonl,
where every line is marked `isSidechain`. At agent_at it tells the sub-agent to finish its step,
report back and stop, and again at each agent_repeat_every after if it carries on, agent_repeat_most
times in all, urgent from agent_urgent_at. If it compacts and grows long again, they start again. It remembers its marks in a state file of the sub-agent's own, so
it never uses up the main chat's nudge, and the main chat's nudges never go to a sub-agent.

The policy lives in nudge.json beside this script, not in the code, so a brain can change
its marks without touching the script. The settings:
  first_at            tokens at the first nudge; 0 turns the nudge off
  repeat_every        tokens between later nudges; 0 means one nudge only
  repeat_most         nudges at most before each compact, the last with last_message; 0 means no end to them
  urgent_at           from this size on, nudges use urgent_message; 0 means never
  every_prompt_after  from this size on, every message the person sends gets prompt_message
                      (needs a UserPromptSubmit hook); 0 means never
  agent_at            tokens in a sub-agent's own conversation at its first nudge,
                      agent_message; 0 means never
  agent_repeat_every  tokens between a sub-agent's later nudges; 0 means one only
  agent_repeat_most   a sub-agent's nudges at most before each compact; 0 means no end to them
  agent_urgent_at     from this size on, a sub-agent's nudges use agent_urgent_message; 0 means never
  agent_compact_at    a sub-agent's own automatic compact is held until this size; 0 means never held
  tell_person         true also shows the message to the person in Claude Code
  state_dir           where it remembers which nudges a session has had; "" means the
                      system's temp folder
  message, last_message, urgent_message, prompt_message, agent_message, agent_urgent_message
                      what it says; {size} and {mark} are filled in, like "312,000"
  compacted_message, unsaved_message
                      what a chat is told after a compact, saved or not; {note} is filled in
Anything left out of nudge.json takes the default below.

It never breaks a session: on any error, a missing transcript or bad settings it prints
nothing and exits 0. It stays silent on a Stop that is already continuing because of a stop
hook (`stop_hook_active`), so it can't loop, and in a sub-agent on anything but PostToolUse.

By hand: `python3 skills/handoff/nudge.py --size TRANSCRIPT.jsonl` prints a conversation's
size, a sub-agent's log included. Tests pipe made-up hook input in, with `--settings FILE`
for other settings. Python 3.8 or later, standard library only.
"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(HERE, "nudge.json")
DEFAULTS = {
    "first_at": 225000,
    "repeat_every": 15000,
    "repeat_most": 3,
    "urgent_at": 0,
    "every_prompt_after": 0,
    "agent_at": 300000,
    "agent_repeat_every": 15000,
    "agent_repeat_most": 3,
    "agent_urgent_at": 330000,
    "agent_compact_at": 350000,
    "tell_person": False,
    "state_dir": "",
    "message": ("Save-and-carry-on nudge: this conversation is about {size} tokens, past the {mark} mark. It will "
                "compact itself soon, and you'll carry on from the job's task note. Save what was decided and learned "
                "where it belongs, rewrite the task note so it's true now, commit it with \"Carry on from <the note's "
                "path>\" in the message, push, and go straight on with the work (skills/handoff/SKILL.md)."),
    "last_message": ("Save-and-carry-on nudge, the last before it compacts: this conversation is about {size} tokens, "
                     "past the {mark} mark. Add anything said, decided or done since your last save to the job's task "
                     "note, commit it with \"Carry on from <the note's path>\" in the message, push, and go straight on."),
    "compacted_message": ("This chat was just compacted. Its hand-off is {note}: read it before your next step, and where "
                          "it and the summary differ, the note is right. Then carry on with the work."),
    "unsaved_message": ("This chat was just compacted, and nothing was saved first. If a job is under way, bring its task "
                        "note ({note}) up to date from the summary and commit it before your next step. Then carry on."),
    "urgent_message": ("Hand-off nudge, urgent: this conversation is about {size} tokens, past {mark}. Long "
                       "conversations get slower, cost more and lose detail. Finish the step you're on, then "
                       "hand off now, the way the handoff skill (skills/handoff/SKILL.md) says, and tell the "
                       "person the hand-off's path to paste into a new chat."),
    "prompt_message": ("This conversation is about {size} tokens, past {mark}. Before anything else, tell the "
                       "person it's time to start a fresh chat. If there's no hand-off yet, write one the way "
                       "the handoff skill (skills/handoff/SKILL.md) says, and give them its path to paste."),
    "agent_message": ("Sub-agent hand-off nudge: your own conversation is about {size} tokens, past the {mark} mark "
                      "for agents. Finish the step you're on, then write your report back the way the handoff skill "
                      "(skills/handoff/SKILL.md, \"Briefs and reports\") says: what's done, what's left, and where "
                      "everything is. Then stop: the session that started you picks up from your report."),
    "agent_urgent_message": ("Sub-agent hand-off nudge, urgent: your own conversation is about {size} tokens, past {mark}. "
                             "Stop now: write your report back the way the handoff skill (skills/handoff/SKILL.md, "
                             "\"Briefs and reports\") says, with what's done, what's left and where everything is, push "
                             "what you have, and stop. The session that started you picks up from your report."),
}
OLD = -1                 # a message from before the chat last compacted: its size is the old conversation's
SAVED = re.compile(r"Carry on from\s+[`'\"]?(knowledge/[^\s`'\"]+?\.md)")
NOTE = re.compile(r"knowledge[\\/]+tasks[\\/]+([a-z0-9][a-z0-9-]*)\.md")
CHUNK = 64 * 1024        # bytes read at a time, from the end of the transcript
MOST = 64 * 1024 * 1024  # bytes it reads back at most, so a huge log can't stall a hook


def settings(path=SETTINGS):
    out = dict(DEFAULTS)
    try:
        with open(path, encoding="utf-8") as fh:
            got = json.load(fh)
        out.update({k: v for k, v in got.items() if k in DEFAULTS})
    except (OSError, ValueError, AttributeError):
        pass
    return out


def tokens(value):
    try:
        return max(int(value or 0), 0)
    except (TypeError, ValueError):
        return 0


def size_of(line, side=False, since=""):
    """The conversation's size from one transcript line, if it's an assistant message with usage: a main-thread one,
    or with side true any, since every line in a sub-agent's own log is a sidechain one. OLD if it's from before since."""
    if b'"assistant"' not in line or b'"usage"' not in line:
        return None
    try:
        entry = json.loads(line)
    except ValueError:
        return None
    if not isinstance(entry, dict) or entry.get("type") != "assistant" or (entry.get("isSidechain") and not side):
        return None
    if since and str(entry.get("timestamp") or "") < since:
        return OLD
    usage = (entry.get("message") or {}).get("usage") or {}
    total = sum(tokens(usage.get(k)) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return total or None  # a stand-in message (an error, say) has no usage: keep looking


def conversation_size(path, side=False, since=""):
    """Tokens in the conversation as of its newest assistant message (main-thread, unless side), read from the end of the log.
    None if that message is from before since, when the chat last compacted."""
    with open(path, "rb") as fh:
        fh.seek(0, os.SEEK_END)
        pos = fh.tell()
        rest, read = b"", 0
        while pos > 0 and read < MOST:
            step = min(CHUNK, pos)
            pos -= step
            read += step
            fh.seek(pos)
            lines = (fh.read(step) + rest).split(b"\n")
            rest = lines.pop(0)  # may be the end of a line that starts further back
            for line in reversed(lines):
                n = size_of(line, side, since)
                if n:
                    return None if n == OLD else n
        n = size_of(rest, side, since) if pos == 0 else None
        return None if n == OLD else n


def notes_named(path, since=""):
    """From the chat's own log: the note it named in a save ("Carry on from <path>" in a commit) after since, and the
    note to hand back: the last it named, else the last task note it wrote or committed. A chat can touch several task
    notes, so what it named comes first."""
    saved = named = wrote = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"tool_use"' not in line or "knowledge" not in line:
                continue
            try:
                entry = json.loads(line)
                parts = entry["message"]["content"]
            except (ValueError, KeyError, TypeError):
                continue
            if entry.get("isSidechain") or not isinstance(parts, list):
                continue
            for part in parts:
                given = part.get("input") if isinstance(part, dict) and part.get("type") == "tool_use" else None
                if not isinstance(given, dict):
                    continue
                command = str(given.get("command") or "")
                told = SAVED.findall(command) if "git" in command else []
                if told:
                    named = told[-1]
                    if str(entry.get("timestamp") or "") >= since:
                        saved = named
                if part.get("name") in ("Edit", "Write") or "git commit" in command:
                    found = [n for n in NOTE.findall(str(given.get("file_path") or command))]
                    wrote = f"knowledge/tasks/{found[-1]}.md" if found else wrote
    return saved, named or wrote


def state_file(conf, name):
    folder = conf.get("state_dir") or os.path.join(tempfile.gettempdir(), "handoff-nudge")
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", name)[:200]
    return os.path.join(folder, name + ".json")


def load_state(path):
    try:
        with open(path, encoding="utf-8") as fh:
            got = json.load(fh)
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(path, state):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    os.replace(tmp, path)


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"  # as the transcript writes it


def mark_for(size, conf, first_key="first_at", every_key="repeat_every"):
    """The highest mark the size has passed, or 0 (a sub-agent's with agent_at and agent_repeat_every)."""
    first, every = tokens(conf[first_key]), tokens(conf[every_key])
    if not first or size < first:
        return 0
    return first + ((size - first) // every) * every if every else first


def fill(template, size, mark):
    return str(template).replace("{size}", f"{size:,}").replace("{mark}", f"{mark:,}")


def agent_log(hook, agent):
    """A sub-agent's own log: the agent_transcript_path the hook gives, or the one Claude Code keeps beside the main
    transcript (<dir>/<session>.jsonl -> <dir>/<session>/subagents/agent-<agent_id>.jsonl). None if it isn't there."""
    paths = [os.path.expanduser(str(hook["agent_transcript_path"]))] if hook.get("agent_transcript_path") else []
    main = os.path.expanduser(str(hook.get("transcript_path") or ""))
    if main.endswith(".jsonl") and re.match(r"^[A-Za-z0-9_-]+$", agent):
        names = ["agent-" + agent + ".jsonl"] + ([agent + ".jsonl"] if agent.startswith("agent-") else [])
        if os.path.basename(main) in names:
            paths.append(main)  # the hook gave the sub-agent's own log already
        paths += [os.path.join(main[:-len(".jsonl")], "subagents", name) for name in names]
    return next((p for p in paths if os.path.isfile(p)), None)


def agent_nudge(hook, conf, session, agent):
    """A sub-agent's nudge, at agent_at tokens of its own conversation and each agent_repeat_every after, agent_repeat_most
    times at most, urgent from agent_urgent_at: what to print, and the state to save."""
    at, every, most = tokens(conf["agent_at"]), tokens(conf["agent_repeat_every"]), tokens(conf["agent_repeat_most"])
    if not at:
        return None, None
    path = state_file(conf, f"{session}.agent-{agent}")  # its own file, so the main chat's nudge is never used up
    state = load_state(path)
    last = tokens(state.get("last_mark"))
    log = agent_log(hook, agent)
    size = conversation_size(log, side=True) if log else None
    if not size:
        return None, None
    if last and size < at:  # it has compacted since its last nudge: its nudges start again
        return None, (path, dict(state, last_mark=0, size=size, at=stamp()))
    mark = mark_for(size, conf, "agent_at", "agent_repeat_every")
    if every and most:
        mark = min(mark, at + every * (most - 1))
    if mark <= last:
        return None, None
    urgent = tokens(conf["agent_urgent_at"])
    message = fill(conf["agent_urgent_message"] if urgent and mark >= urgent else conf["agent_message"], size, mark)
    out = {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}
    if conf.get("tell_person") is True:
        out["systemMessage"] = message
    return out, (path, dict(state, agent_id=agent, last_mark=mark, size=size, event="PostToolUse", at=stamp()))


def just_now(when, seconds=20):
    """Whether a stamp is from the last few seconds. A cloud chat with one repo loads the hooks twice, from the brain's
    own settings and from the home folder's (cloud-setup.sh), and the second must not take the first's work for a new compact."""
    try:
        then = datetime.strptime(str(when), "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return False
    return 0 <= (datetime.now(timezone.utc) - then).total_seconds() < seconds


def compacted(hook, conf, session):
    """The chat has just compacted: hand it its note back, and start its nudges again."""
    path = state_file(conf, session)
    state = load_state(path)
    if just_now(state.get("compacted_at")):
        return None, None  # a second copy of this hook, on the same compact: the first has said it
    note = saved = None
    log = os.path.expanduser(str(hook.get("transcript_path") or ""))
    if os.path.isfile(log):
        saved, note = notes_named(log, str(state.get("compacted_at") or ""))
    text = str(conf["compacted_message"] if saved else conf["unsaved_message"])
    text = text.replace("{note}", saved or note or "in knowledge/tasks/")
    out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
    return out, (path, {"compacted_at": stamp(), "compacts": tokens(state.get("compacts")) + 1, "note": saved or note})


def hold_compact(hook, conf):
    """autoCompactWindow applies to sub-agents too, and would compact them before their own nudge. So hold a sub-agent's
    automatic compact until agent_compact_at. One below first_at is on a model with a small window: never hold that."""
    until = tokens(conf["agent_compact_at"])
    if not until or not hook.get("agent_id") or hook.get("trigger") != "auto":
        return None
    log = agent_log(hook, str(hook["agent_id"]))
    size = conversation_size(log, side=True) if log else None
    if size and tokens(conf["first_at"]) <= size < until:
        return {"decision": "block", "reason": "A sub-agent's compact waits for its own nudge."}
    return None


def decide(hook, conf):
    """What to print for this hook call, as a dict, or None; and the state to save, or None."""
    event = hook.get("hook_event_name")
    session, transcript = hook.get("session_id"), hook.get("transcript_path")
    if event == "PreCompact":
        return hold_compact(hook, conf), None
    if event == "SessionStart" and hook.get("source") == "compact" and session and not hook.get("agent_id"):
        return compacted(hook, conf, str(session))
    if event not in ("PostToolUse", "Stop", "UserPromptSubmit") or not session:
        return None, None
    if hook.get("agent_id"):
        # A sub-agent's call: its own nudge, after a tool call; the main chat's nudges never go to it.
        return agent_nudge(hook, conf, str(session), str(hook["agent_id"])) if event == "PostToolUse" else (None, None)
    if not transcript:
        return None, None
    if event == "Stop" and hook.get("stop_hook_active"):
        return None, None  # already continuing because of a stop hook; the next call can nudge
    path = state_file(conf, str(session))
    state = load_state(path)
    last = tokens(state.get("last_mark"))
    first, every, prompt_after = tokens(conf["first_at"]), tokens(conf["repeat_every"]), tokens(conf["every_prompt_after"])
    most = tokens(conf["repeat_most"])
    final = first + every * (most - 1) if every and most else 0 if every else first
    if (not first or (final and last >= final)) and not (event == "UserPromptSubmit" and prompt_after):
        return None, None  # nothing left to say this session: skip reading the log
    transcript = os.path.expanduser(str(transcript))
    if not os.path.isfile(transcript):
        return None, None
    size = conversation_size(transcript, since=str(state.get("compacted_at") or ""))
    if not size:
        return None, None
    mark = mark_for(size, conf)
    if final:
        mark = min(mark, final)
    message, new_state = None, None
    if mark > last:
        urgent = tokens(conf["urgent_at"])
        kind = "urgent_message" if urgent and mark >= urgent else "last_message" if every and mark == final else "message"
        # One in the middle is only for a chat that hasn't saved since the last nudge; the last always comes.
        if not (kind == "message" and last and notes_named(transcript, str(state.get("at") or ""))[0]):
            message = fill(conf[kind], size, mark)
        new_state = dict(state, last_mark=mark, size=size, event=event, at=stamp() if message else state.get("at"))
        new_state["marks"] = sorted(set(state.get("marks", [])) | {mark})
    elif event == "UserPromptSubmit" and prompt_after and size >= prompt_after:
        message = fill(conf["prompt_message"], size, prompt_after)
    if not message:
        return None, (path, new_state) if new_state else None
    if event == "Stop":
        out = {"decision": "block", "reason": message}
    else:
        out = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}
    if conf.get("tell_person") is True:
        out["systemMessage"] = message
    return out, (path, new_state) if new_state else None


def main(argv):
    conf_path = SETTINGS
    if len(argv) >= 2 and argv[0] == "--size":
        print(conversation_size(argv[1]) or conversation_size(argv[1], side=True) or 0)  # a sub-agent's log is all sidechain
        return
    if len(argv) >= 2 and argv[0] == "--settings":
        conf_path = argv[1]
    hook = json.loads(sys.stdin.read() or "{}")
    if not isinstance(hook, dict):
        return
    out, save = decide(hook, settings(conf_path))
    if save:
        save_state(*save)  # remember it first, so a failed save can't nudge on every call
    if out:
        sys.stdout.write(json.dumps(out) + "\n")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except BaseException:  # never break a session, whatever went wrong
        pass
    sys.exit(0)
