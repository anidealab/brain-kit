# Copied skills: how they're kept, and the plain way

Most of the brain's skills are copied from outside and kept as they came ([the skills list](../README.md) says which are which, and `skills/lists/sources.md` names each one's source). Read this when a copied skill's folder, name or links puzzle you, or when one tells you to use a tool only Claude's apps have. How to copy one in and update it: [copy-skills](SKILL.md).

## How they're kept
Kept as they came, from Anthropic first, then the companies behind the tools, then very popular collections. All are under the MIT or Apache 2.0 licence. What was changed, and nothing else: each folder's name (an Anthropic plugin's skill is `<plugin>-<skill>`, another source's `<source>-<skill>`), its `name:` line to match, and links to shared files, which are in [anthropic-plugins/](../anthropic-plugins/) (Anthropic's plugins' notes and licences) and [sources/](../sources/) (each other source's README and licence). Where a copied skill names a sibling as `superpowers:<name>`, the brain's copy is `superpowers-<name>`, and the same for the other sets. Where one asks for more reviewers, tests or checks than the core's "best guess, light checks" and "one check is enough", the core wins; how a job is split among agents is the [agent-tree skill's](../agent-tree/SKILL.md) call. An email, reply, letter or other message a skill drafts for someone outside the brain follows the core's rule on the sign-off, whatever the skill's own template says.

## Claude-only parts, and the plain way
Some of these skills were written for Claude's apps. Any agent can do the same with these swaps.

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
