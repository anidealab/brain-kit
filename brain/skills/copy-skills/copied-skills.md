# Copied skills: how they're kept, and the plain way

Read this when a skill tells you to use a tool only Claude's apps have, or when a skill kept whole from another maker ([lists/sources.md](../lists/sources.md) names them) puzzles you. How to bring one in: [copy-skills](SKILL.md).

## How one is kept whole
As it came, apart from its folder's name (`<source>-<skill>`), its `name:` line to match, and links to shared files, which go in [sources/](../sources/) with the maker's README and licence. Where the core's "best guess, light checks" and "one check is enough" ask for less than the skill does, the core wins; how a job is split among agents is the [agent-tree skill's](../agent-tree/SKILL.md) call. A message it drafts for someone outside the brain follows the core's rule on the sign-off.

## Claude-only parts, and the plain way
Some skills were written for Claude's apps. Any agent can do the same with these swaps.

| When a skill says | Do this instead |
|---|---|
| Render or publish an artifact, show a preview | Write the file, save it where any agent can get it, and open it in a browser or send it to the owner as a chat download. Never a Claude artifact or a preview that lives only in the chat |
| Present a file to the owner (`SendUserFile`, `present_files`) | Whatever your app has for sending the owner a file as a download; without one, give its path on their PC. Never a GitHub link instead |
| Connectors, or "suggest a connector" | Use whatever tool you have for that app, and tell the owner in words which app to connect |
| Ask with choice cards | Ask in plain text, with numbered options |
| Spawn subagents | Use your tool's own agents; with none, do the steps yourself, keeping long output short, or hand a big piece to a fresh session with a hand-off as its brief |
| Set up a scheduled task | A row in routines (`knowledge/systems/routines.md`); a scheduled AI job needs the owner's yes |
| Claude's memory, a `CLAUDE.md` memory or `TASKS.md` | The brain's own notes: the knowledge library (`knowledge/README.md`), with tasks on its tasks shelf |
| Claude in Chrome, the built-in browser, computer use | Your own browser or desktop tool, or a job on the owner's PC ([my-pc](../my-pc/SKILL.md)); never a script-driven browser on other people's sites ([page-fetch](../page-fetch/SKILL.md)) |
