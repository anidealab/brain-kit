---
name: find-skills
description: "How to find and add a good skill from outside the brain: what's already here, which sources to trust first (Anthropic, then the company behind a tool, then very popular collections), the quality bar, copying a skill in unchanged, its licence, listing it, and keeping copied skills up to date. Use when the owner asks for a skill, or when a job would go better with one the brain doesn't have."
---

# Finding skills
The brain starts with the kit's skills. Everything else comes in when a job needs it, and only good ones: Anthropic's first, then very popular or highly rated ones on GitHub.

## First, check what's here
- The [skills list](../README.md).
- **Claude's own skills.** A Claude session already has Anthropic's skills for Word, PDF, Excel and PowerPoint files, deep research and a few more, so don't copy those in. Another agent can copy them from [anthropics/skills](https://github.com/anthropics/skills) when it needs them; some are licensed for your own use only.

## Where to look, in order
1. **Anthropic's:** [anthropics/skills](https://github.com/anthropics/skills), [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) (business, marketing, sales, finance, design, engineering, data), [anthropics/financial-services-plugins](https://github.com/anthropics/financial-services-plugins) and [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official). In a Claude session they're also in `/mnt/skills/` and `~/.claude/`.
2. **The company behind the tool,** when a job uses one: for example [cloudflare/skills](https://github.com/cloudflare/skills), [stripe/ai](https://github.com/stripe/ai), [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills), [supabase/agent-skills](https://github.com/supabase/agent-skills), [expo/skills](https://github.com/expo/skills), [firebase/agent-skills](https://github.com/firebase/agent-skills), [huggingface/skills](https://github.com/huggingface/skills), [openai/skills](https://github.com/openai/skills), [elevenlabs/skills](https://github.com/elevenlabs/skills), [remotion-dev/skills](https://github.com/remotion-dev/skills) and [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (video made with code).
3. **Community collections with a big following.** The bar is tens of thousands of GitHub stars, or an official company repo. Stars as counted on 19 Oct 2026: [obra/superpowers](https://github.com/obra/superpowers) about 302k (planning, debugging, testing), [mattpocock/skills](https://github.com/mattpocock/skills) about 296k, [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) about 108k, [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) about 55k, [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) about 50k; also [pbakaus/impeccable](https://github.com/pbakaus/impeccable), [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) and [emilkowalski/skills](https://github.com/emilkowalski/skills) for better-looking sites, and [trailofbits/skills](https://github.com/trailofbits/skills) for security. Rankings to check: [skills.sh](https://skills.sh) and `LinklyAI/best-skills` on GitHub.

If nothing passes the bar, write a skill from the tool's official docs, with [skill-creator](../skill-creator/SKILL.md).

A skill someone sends as a link to one file ("apply <link>"), from AnIdeaLab or anyone, is saved with [apply-a-skill](../apply-a-skill/SKILL.md), which also says the shape such a file takes.

## Copying one in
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

## Lessons on a copied skill
A copied skill's text stays as it came. When one lets you down, the lesson goes in a `LESSONS.md` in its folder, linked from an `## In this brain` section at the end of its `SKILL.md` ([how skills learn](../brain-spec/SKILL.md#how-skills-learn)).
