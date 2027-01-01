# The AnIdeaLab brain kit: a second brain for Claude, with nothing to install

A free second brain that Claude and other AI agents read and write, so a new chat already knows where each of your projects got to. You set it up in your browser, in four steps, on Windows, a Mac or a phone. There's no code to write.

**This kit is public, for anyone to use.** The brain you make from it is private: your own copy, in your own GitHub account, as plain Markdown files.

**[Start a brain in four steps](#start-a-brain)** · [Questions](#questions) · [Tutorials for your first days](https://anidealab.com/second-brain/tutorials)

## What's in a brain
- **A core page** (`CLAUDE.md`) every agent reads first: what the brain is, and how you like agents to work.
- **Skills:** more than 80 how-tos your agents follow for common jobs, from building a website to writing a proposal.
- **A knowledge library:** a shelf each for your projects, decisions, ideas, tasks and people. Your agents add to it as you work.

## Start a brain
Four steps, and a phone will do. A fifth, for your computer, is recommended. Your brain is kept on GitHub, in a private repo that's yours, and your AI agent works in it from your browser.

1. **Get a Claude Pro plan,** or above: [claude.com/pricing](https://claude.com/pricing). Your agent is Claude, and working in a brain needs a paid plan. If you have one already, go on to step 2.
2. **[Make your brain](https://github.com/new?template_owner=AnIdeaLab&template_name=second-brain&name=my-brain-ail&visibility=private).** The link opens GitHub, where your brain is kept. Sign in, or make a free account, then press "Create repository". Leave it set to Private.
3. **Connect Claude to your brain.** Open [claude.ai/code](https://claude.ai/code). The first time, Claude needs GitHub connected: press "Connect GitHub" and allow it. Back in Claude, the repo list still says there are none; that's normal. Press "Install the Claude GitHub App", leave All repositories on, and press Install & Authorize. Back in Claude, `my-brain-ail` is in the list. Pick it.
4. **Say hello.** With `my-brain-ail` picked in Claude, send this:

   ```
   This is my new second brain. Read CLAUDE.md and get me set up.
   ```
   It asks you a few questions and sets everything up from there. Every chat after that starts the same way: a new session with `my-brain-ail` selected.
5. **Use it on your computer too** (recommended), so your agent can do things there from any chat: sort out a folder, make a video, set up a program. Get the [Claude app](https://claude.ai/download) and sign in. Open Settings, Claude Code, Remote Control, and choose "Continue and start new sessions". Turn on "Let cloud sessions use this computer", and press Allow. Press Add folder, and pick Documents. Keep the app open while you use it. For jobs while the app's closed, there's one line to paste: [On your computer](#on-your-computer-if-you-like).

The same steps are on AnIdeaLab's site, [anidealab.com/second-brain](https://anidealab.com/second-brain), with tutorials for your first days with a brain, and you can have AnIdeaLab set yours up for you there if you'd rather.

## Questions

### How do I make Claude remember everything across chats?
Claude's own memory keeps the things it picks out about you. A second brain keeps the work itself: where each project's up to, what you decided and why, and what's next. Claude reads those notes at the start of each chat and adds what's new. It works in chats you start with your brain picked, at [claude.ai/code](https://claude.ai/code). [Both ways, compared](https://anidealab.com/make-claude-remember).

### What does it cost?
The kit is free. You need a Claude Pro plan or above, paid to Claude, and a free GitHub account. AnIdeaLab can also set a brain up for you, from your own files, for a one-off price: [what a set-up costs](https://anidealab.com/second-brain-cost).

### Does it work on a Mac, or a phone?
Yes. A brain lives online, so it works from a browser on Windows, a Mac or a phone. The two extras [for your computer](#on-your-computer-if-you-like) are for Windows and Mac.

### Do I need Obsidian, or to know how to code?
No to both. Obsidian is a free extra that shows your brain as a map.

### Who can see my notes?
Your brain is a private repo in your GitHub account, so it's you, whoever you invite, and the AI you connect to it. If you add the extras for your computer, the command also invites AnIdeaLab's testing account, so AnIdeaLab can help when something breaks. The [terms of use](TERMS.md) say what it can reach.

### Does it work with ChatGPT, Codex, Cursor or Gemini?
Yes, with any agent that can read and write a GitHub repo. [OTHER-AGENTS.md](OTHER-AGENTS.md) is the guide your agent follows to set it up. The four steps above are for Claude.

## On your computer, if you like
A brain works with nothing on your computer. There are two extras, a few minutes each: your first chat offers both, and the command below adds them:
- **Your computer, with no app open:** you can ask your agent to do things on your PC or Mac from any chat, even from your phone: make a video, sort out a folder, set up a program. It only does what you ask, and you can watch each one as it happens. It works best on a computer that's usually on, but it doesn't have to be: a job asked for while it's off runs once it's back on.
- **Obsidian:** a free app that shows your brain as a map on your computer, where you can read and edit your notes.

Both come from one command, which your first chat gives you along with what to answer. Every brain is called `my-brain-ail` (the name in step 2's link), so there's no name to type: the command finds your brain, puts a copy of it on your computer and adds what you chose. The command also makes a brain by itself, for anyone who'd rather start from their computer: if you have no `my-brain-ail` yet, it makes one.

**On a Windows PC,** open PowerShell (press the Windows key, type powershell, press Enter), paste this line and press Enter:

```
irm https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/install.ps1 | iex
```

**On a Mac,** open Terminal (press Command and Space, type terminal, press Enter), paste this line and press Enter:

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/install.sh)"
```

What each command does, step by step, and what to add if your brain has another name: [install/README.md](install/README.md).

## What the four steps do
- step 2 copies the template repo, [AnIdeaLab/second-brain](https://github.com/AnIdeaLab/second-brain), into a new private repo on your GitHub account. The template is [brain/](brain/) as it is on this repo's `next` branch, so a new brain has the newest work;
- a moment later a workflow in your new repo runs once, on GitHub's machines: it fills in that day as your brain's start, sends AnIdeaLab a setup report (the day the brain was started, nothing else), so new brains can be counted, and turns itself off;
- your first chat follows the brain's [getting-started skill](brain/skills/getting-started/SKILL.md): it checks the repo is private, gets to know you by reading the documents on your computer (recommended; or it asks a few questions, if you'd rather), writes your first notes, offers the two extras for your computer (or, after step 4, tests the computer's connection), and shows you around;
- the kit is free under AnIdeaLab's [terms of use](TERMS.md), which your first chat points you to.

## Brain updates
AnIdeaLab sends fixes, new rules and new parts to brains made from the kit. A brain checks for new ones once a day, when its owner starts a session, and its weekly tidy-up checks too; its agent reads the owner a short summary of each, and applies it only if they say go. After applying one, `brain_update.py compare` checks the whole brain against `brain/` as it is at that update, the exemplar.

## What's here
- **[brain/](brain/)**: the kit's brain as a new one gets it, with `{KIT_DATE}` and `{KIT_ISO}` where each brain has its own start date.
- **[install.ps1](install.ps1), [install.sh](install.sh) and [install/](install/)**: the one command for a brain's extras on a computer, which can also make a brain by itself: its script for Windows and for a Mac (and [connect.ps1](connect.ps1) and [connect.sh](connect.sh), the start page's step 4, which run them before the first chat and end by sending the owner on to their first message), and the installers and START-HEREs they run and point to ([what they do](install/README.md)), with the parts a Mac brain gets in [install/mac-brain/](install/mac-brain/).
- **[template/](template/)**: what a brain made the no-install way ([Start a brain](#start-a-brain)) has on top of `brain/`: the script that fills in its start date and writes its setup report, the workflow that runs it once, and the template repo's page for visitors (`.github/README.md`, which GitHub shows ahead of the brain's own front door, and which the script takes out when a brain starts). The kit's "Publish the template" workflow puts `brain/` (as it is on the `next` branch) and these in the template repo, [AnIdeaLab/second-brain](https://github.com/AnIdeaLab/second-brain), which an owner makes their brain from with GitHub's "Use this template". `tools/template-setup.ps1` sets that repo up.
- **[OTHER-AGENTS.md](OTHER-AGENTS.md)**: for an owner whose agent isn't Claude (Codex, Gemini, Cursor, Copilot, ChatGPT and the like): guidelines their agent follows to set the brain up for itself. AnIdeaLab's site points there.
- **[sign-off-links.md](sign-off-links.md)**: which AnIdeaLab.com page the sign-off links to, by the reader's field. A brain's daily update check takes the newest copy by itself, without asking its owner.
- **[updates/](updates/)**: one message per update, newest last, each starting with a summary for the owner. The commit that added each one holds `brain/` as of that update, and `brain_update.py` merges the difference into a brain with a three-way merge, so the brain's own changes elsewhere stay.
- **[messages/](messages/)**: a message to every brain at once, for something every owner should know now (a security fix, big news); a brain's daily check shows each one word for word in the owner's next session and asks to mark it read.
- **[inbox/](inbox/)**: after each update, a brain sends a report of how it went to AnIdeaLab's private inbox, so the kit gets better.
- **[TERMS.md](TERMS.md)**: AnIdeaLab's terms of use for the kit, which the installer asks each owner to accept.
- **[testing/](testing/)**: AnIdeaLab's scripts for its testing account, which the installer invites to each new brain's repo, as the terms say: `diagnostic-setup.ps1` invites it to a brain made before the installer did, and `copy-brains.ps1` copies the brains it's invited to. `network-check.ps1` is for a PC whose install stops on a download: it changes nothing, and saves and copies a report of the PC's antivirus, proxy, DNS and how GitHub's downloads answer.
- **[set-up/](set-up/)**: what AnIdeaLab runs for its paid set-up, not part of a brain: "index my computer", which the installer runs last when `BRAIN_KIT_SETUP=1` is set: it reads a set-up buyer's documents from the last year and turns them into text for their brain.
- **[tools/kit.py](tools/kit.py)**: the kit's build, which checks it after each change (a brain made on a Mac too), and makes the zip a Windows owner can install from instead of the one command. How to work on the kit: [CLAUDE.md](CLAUDE.md).
- **[.github/workflows/](.github/workflows/)**: the kit's own workflows: one tries the Mac installer on GitHub's Macs, one publishes the template.

## Licence
MIT for the kit's own files ([LICENSE](LICENSE)). The skills in `brain/skills/` that came from other makers, whole or cut down, keep their makers' licences, MIT or Apache 2.0: each says where it came from, and the licence files are in its folder or in [brain/skills/sources](brain/skills/sources).
