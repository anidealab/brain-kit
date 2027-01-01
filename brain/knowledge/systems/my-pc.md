---
about: "The owner's Windows PC: how agents reach it (a folder shared from the Claude app, or the my-pc runner), the brain's folder on it and its layout, and what's on it. Read for facts about the PC; how to run a job is the my-pc skill."
tags: [the-brain]
updated: {KIT_DATE}
---
# The owner's PC

Agents reach the PC by a folder shared from the Claude app, by a runner, or both ([which way](../../skills/my-pc/SKILL.md#which-way-onto-the-computer)). With no install command run, there's no runner, and the folder lines below don't apply. With one, the PC is a GitHub Actions self-hosted runner for this brain's repo, labelled `my-pc` (and `gpu` with an NVIDIA card), started hidden when the owner signs in to Windows, under their own account, so it runs while they're signed in (a PC set up by an earlier kit starts it through a small script at sign-in, or runs it as a Windows service; both still work, and the my-pc skill has the one command that moves it). The installer set it up; `skills/my-pc/setup-runner.ps1` sets it up again. **How to run a job on it** is the [my-pc skill](../../skills/my-pc/SKILL.md). `skills/my-pc/check-setup.ps1` checks the whole setup and changes nothing; with `-Send` its report also lands on this shelf, as `setup-check.md`.

## Folder layout
**The brain's folder on this PC:** `C:\ai-link-ail`
A PC set up before brain update 13 has `C:\AI-Brain-Link` and keeps it, and then this line and the layout below say that instead.
```
C:\ai-link-ail\
  _runner\        the Actions runner (its checkouts go in _runner\_work\)
  _logs\          pc-run output, one UTF-16 log per run
  Tools\          shared tools, and watch-jobs.ps1 (the job window)
  <repo name>\    the owner's copy of this brain, opened in Obsidian if they have it
  Repos\<name>\  the owner's code repos, each cloned when first needed
  My Brain Files\  the owner's files: everything that's not a note or code, a folder for each project
  <Project>\<Stage>\<job>\   a job's working files, made when a job first needs it
```

## What's on the PC
*Not checked yet: the getting-started skill fills this in from a first job on the PC.*
