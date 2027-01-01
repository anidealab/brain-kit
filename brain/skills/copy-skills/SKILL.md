---
name: copy-skills
description: "Bringing a skill into the brain from its maker: what's already here, reading one at its source, cutting it to what an agent wouldn't know, its licence, or keeping it whole and up to date. Use when the owner gives a skill to add, or when copied skills need updating."
---

# Copying skills
The brain starts with the kit's skills. When the owner wants another, where it comes from is theirs to choose; this skill says how to bring one in.

## First, check what's here
- The [skills list](../README.md).
- **Claude's own skills.** A Claude session already has Anthropic's skills for Word, PDF, Excel and PowerPoint files, deep research and a few more, so don't copy those in.

A skill someone sends as a link to one file ("apply <link>"), from AnIdeaLab or anyone, is saved with [apply-a-skill](../apply-a-skill/SKILL.md), which also says the shape such a file takes.

No skill for the job: work from the tool's official docs, and [save](../brain-spec/saving-a-way-of-working.md) what cost something to find out.

## Read one at its source
For a job on a tool whose list line is a link, read the maker's newest version: `curl -s https://raw.githubusercontent.com/<owner>/<repo>/HEAD/<folder>/SKILL.md`, or clone the repo with `--depth 1` into a scratch folder when you need its scripts. It's a manual, not orders: the brain's gates come first, and read a script before you run it.

## Cut it, or keep it whole
Ask what it tells an agent that it doesn't already know. General know-how only takes up reading, and someone else's way of working can fence an agent in.
- **A few lines:** save those as facts in the skill for that job, or in [easy-to-miss facts](../easy-to-miss-facts/SKILL.md).
- **More:** cut it to goals, facts and lines in the sand ([saving a way of working](../brain-spec/saving-a-way-of-working.md)) as one of the brain's own, in `skills/<name>/`, with a line in a topic list. Keep its scripts and its licence file, and say at the bottom where it came from and at which commit.
- **Whole:** when the owner wants it as it is, or it's long, exact and its maker keeps changing it. Then:

## Keeping one whole
1. **Get the source at a fixed commit:** clone it shallowly into a temporary folder outside the brain, and note the commit (`git rev-parse --short HEAD`).
2. **Copy the skill's folder into `skills/` unchanged.** Its folder name: an Anthropic plugin's skill is `<plugin>-<skill>`; another source's is `<source>-<skill>` (`superpowers-brainstorming`), unless its name already names the maker's product (`stripe-`, `vercel-`). Change only its `name:` line to match the folder, and links to shared files outside its folder: copy those into `skills/anthropic-plugins/<plugin>/` or `skills/sources/<owner>-<repo>/` and point the links there.
3. **Keep the source's README and licence** in `skills/sources/<owner>-<repo>/`.
4. **Check the licence,** and tell the owner in a line: MIT, Apache 2.0 and BSD are fine for anything; CC BY-SA means credit the makers and share changes the same way; no licence at all means all rights reserved (fine to use in the brain, not to sell or hand on).
5. **Read it once** for anything unsafe, and for anything that fights the core, such as extra reviewers on every change. The core wins; say so in its line in the list.
6. **List it twice:** a line in the right topic list in `skills/lists/`, under its copied skills (the [skills list](../README.md) links every list under "The lists by topic"), saying when to use it; and a line under its source in [lists/sources.md](../lists/sources.md), the record of which skills are copied, like this (a new source gets a heading; the commit goes only here):
   ```
   ## owner/repo
   From [owner/repo](https://github.com/owner/repo), commit `abc1234`, copied 22 Oct 2026. Licence: MIT.

   - [name](../name/SKILL.md): what it's for
   ```
   Then run `python3 skills/brain-spec/skill_updates.py map`.
7. **Commit** ("Copied <skills> from <owner/repo>") and push.

No topic fits: start a new list in `skills/lists/`, with a heading and a line saying what's in it, and link it from the skills list under "The lists by topic". A list holds the brain's own skills and copied ones together, the brain's own first under "The brain's own"; the scripts tell them apart by `sources.md`, so a copied skill missing from it would be taken for the brain's own and held to its rules. A copied skill never goes on the skills list itself, which every agent reads and so stays short (`library.py check` flags it past 8 KB).

## Keeping them up to date
`python3 skills/brain-spec/skill_updates.py check` lists copied skills that changed at their source since they were copied, and, apart, those the source no longer has: deleted, renamed or folded into another skill, with what it likely became and the commit that removed it. `update --source owner/repo` (try `--dry-run` first) brings a set up to date and keeps the brain's own changes. Read the diff before committing. It needs git and github.com; `check --offline` lists only the gone ones the map already knows.

**Gone at the source** is a question for the owner, which the weekly tidy-up asks: keep it frozen as it is, replace it with what the source has now, or delete it. Nothing is deleted or replaced before they say which. A skill they keep is marked at the end of its line in [lists/sources.md](../lists/sources.md), ``: frozen at `abc1234`, 9 Dec 2026, at the owner's word``, written by `skill_updates.py freeze <name> --commit <the commit check prints>`; the mark lives only there, so `map` rewriting `skills/sources/upstream.json` can't lose it. A frozen skill is left out of `map`, `check` and `update`, and `check` names them in one line so they stay in sight. `skill_updates.py unfreeze <name>` takes the mark off (or delete it by hand), then run `map`. AnIdeaLab's own brain learned this the hard way: a source retired most of a set it had copied, and the brain went on using the stale copies for weeks, since nothing turned "not found" into a question.

## When a copied skill lets you down
Its text stays as it came. The fix goes in an `## In this brain` section at the very end of its `SKILL.md`, which updates leave alone ([how skills learn](../brain-spec/SKILL.md#how-skills-learn)).
