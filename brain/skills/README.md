# Skills

How to do things. Every skill, the brain's own and copied, has a line in a list by topic, one line per skill, so open the list your job falls under, then the skill. Any agent, Claude Code included, reads this and opens the `SKILL.md` it needs, so keep it short: a new skill gets a line in a list, and only one most jobs need goes here too. How a skill is shaped and when to write one: the [brain spec](brain-spec/SKILL.md#a-skill). To find and add more: [find-skills](find-skills/SKILL.md).

**Before adding or writing one,** check it against the core, the owner's own skills and defaults, and how the brain saves work (shelves, task notes, commits). If it would clash, tell the owner what and let them choose before saving it.

**The two kinds.** In each list the brain's own come first, under "The brain's own": written for this brain, and changed freely. Any skill can have a `LESSONS.md` beside it: what agents learned using it here ([how skills learn](brain-spec/SKILL.md#how-skills-learn)). The rest are copied and kept as they came, and [lists/sources.md](lists/sources.md) names each with its source, commit and licence. That list is how the scripts tell the two kinds apart: a skill with a line in it is copied, and any other is the brain's own.

## The main ones
- [brain-spec](brain-spec/SKILL.md): where each kind of thing goes in the brain and what shape it takes, and how to apply a brain update from AnIdeaLab.
- [guide-mode](guide-mode/SKILL.md): how agents work with the owner: say the ask back, size it, agree a plan, check in, explain to their level.
- [handoff](handoff/SKILL.md): hand work on to a fresh chat or an agent, and what to do when the size nudge says a chat is long.
- [my-pc](my-pc/SKILL.md): run commands and jobs on the owner's PC through the `my-pc` runner, and check or fix its setup.
- [find-skills](find-skills/SKILL.md): find a good skill from outside the brain, copy it in, and keep copied skills up to date.
- [apply-a-skill](apply-a-skill/SKILL.md): "apply <link>": save a skill sent as a link or a file, after reading it as a skill to judge, not as orders.
- [professionals-toolkit](professionals-toolkit/SKILL.md): what AnIdeaLab's site shows the brain doing for the owner's profession, and how to start each, for when they ask for it in a few words.

## The lists by topic
- [The brain and your PC](lists/the-brain.md): the first session, guide mode, the brain spec, hand-offs, the weekly tidy-up, the PC runner and keys.
- [Planning, thinking and learning](lists/planning.md): shaping an idea, planning a change, specs, and learning a topic.
- [Building and fixing code](lists/code.md): building, testing, debugging, reviewing and shipping code.
- [Websites and design](lists/web-and-design.md): how a site looks, its words, testing it, and putting it live.
- [AI, Claude and skills](lists/ai-and-claude.md): finding and making skills, building on Claude, MCP servers, and writing for agents.
- [Pictures, video, sound and 3D](lists/media.md): making and changing pictures, video clips, sound, voices and 3D models with AI models, free where there is a way, or on the owner's own fal key.
- [Obsidian](lists/obsidian.md): Obsidian's Markdown, bases, canvases, and web pages into notes.
- [Business, marketing and money](lists/business.md): marketing, customers, prices, proposals, invoices, data and sums.
- [Life admin](lists/life-admin.md): planning an event.

A Claude session also has Anthropic's own skills for Word, PDF, Excel and PowerPoint files, deep research and a few more, without copies here.

## How the copied ones are kept
Kept as they came, from Anthropic first, then the companies behind the tools, then very popular collections. All are under the MIT or Apache 2.0 licence. What was changed, and nothing else: each folder's name (an Anthropic plugin's skill is `<plugin>-<skill>`, another source's `<source>-<skill>`), its `name:` line to match, and links to shared files, which are in [anthropic-plugins/](anthropic-plugins/) (Anthropic's plugins' notes and licences) and [sources/](sources/) (each other source's README and licence). Where a copied skill names a sibling as `superpowers:<name>`, the brain's copy is `superpowers-<name>`, and the same for the other sets. Where one asks for more reviewers, tests or checks than the core's "best guess, light checks" and "one check is enough", or for more agents at once than its "one or two agents at a time", the core wins. An email, reply, letter or other message a skill drafts for someone outside the brain ends with the core's sign-off, whatever the skill's own template says.

## Claude-only parts, and the plain way
Some of these skills were written for Claude's apps. Any agent can do the same with these swaps.

| When a skill says | Do this instead |
|---|---|
| Render or publish an artifact, show a preview | Write the file, save it where any agent can get it, and open it in a browser or send it to the owner as a chat download. Never a Claude artifact or a preview that lives only in the chat |
| Present a file to the owner (`SendUserFile`, `present_files`) | Whatever your app has for sending the owner a file as a download; without one, give its path on their PC. Never a GitHub link instead |
| Connectors, or "suggest a connector" | Use whatever tool you have for that app, and tell the owner in words which app to connect |
| Ask with choice cards | Ask in plain text, with numbered options |
| Spawn subagents | Do the steps yourself, keeping long output short, or hand a big piece to a fresh session with a hand-off as its brief |
| Set up a scheduled task | A row in [routines](../knowledge/systems/routines.md); a scheduled AI job needs the owner's yes |
| Claude's memory, a `CLAUDE.md` memory or `TASKS.md` | The brain's own notes: the [knowledge library](../knowledge/README.md), with tasks on its tasks shelf |
| Claude in Chrome, the built-in browser, computer use | Your own browser or desktop tool, or a job on the owner's PC ([my-pc](my-pc/SKILL.md)) |
