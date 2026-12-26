# What the one command does

The command that adds a brain's two extras, the runner and Obsidian, on a Windows PC or a Mac. The commands themselves, and what the extras are: [the kit's README](../README.md#on-your-computer-if-you-like).

## If your brain has another name
A brain made before 22 Nov 2026, or one you renamed, has its own name, so your first chat gives you the command with that name in it, `$env:BRAIN_KIT_NAME='<your brain>';` in front on a PC, `BRAIN_KIT_NAME=<your brain>` in front on a Mac:

```
$env:BRAIN_KIT_NAME='<your brain>'; irm https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/install.ps1 | iex
```
```
BRAIN_KIT_NAME=<your brain> /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/install.sh)"
```

## On a Windows PC
[install.ps1](../install.ps1) downloads this repo as a zip (no Git needed yet), unpacks it in a temporary folder and runs [install/install-windows.ps1](install-windows.ps1) from it, which:
- asks you to accept AnIdeaLab's [terms of use](../TERMS.md) first (Y or N), and stops if you don't;
- opens Claude in your browser, to sign in or make an account and choose a paid plan (you can skip it if you're already set up);
- asks whether you'd like Obsidian (Enter is yes): it's an extra, and the brain works without it;
- installs Git and GitHub's command line if they're missing, and Obsidian if you said yes, and signs you in to GitHub in your browser;
- uses your brain, `my-brain-ail` (or the name in `BRAIN_KIT_NAME`), if you've made it already; if not, makes it from [brain/](../brain/), as of the newest update, with the day you install it as its start, in a new private repo on your GitHub account;
- invites AnIdeaLab's testing account to that repo, as the terms say;
- puts your copy in `C:\ai-link-ail\<your brain's name>`;
- sets up the PC runner, if you say yes to it, so you can ask your agent to do things on your PC. It needs no password and starts by itself whenever you sign in to Windows, then asks whether to keep the PC awake while it's plugged in, since a sleeping PC can't run jobs;
- then, if you chose Obsidian, sets it up on your brain, with your edits syncing to GitHub, after the runner so nothing of Obsidian's covers the runner's questions. It doesn't open it: back in your chat, your agent says how to open it, to choose "Trust author and enable plugins", and where the brain graph is.

It's safe to run again: it skips what's already done. Its questions show in yellow, and a click in its window can't pause it. At the end it lists each step and how it went, keeps that in `C:\ai-link-ail\_logs\install.log` (which the brain's setup check reads), and says what to send Claude to get started. The steps in plain words, to send someone: [install/START-HERE.txt](START-HERE.txt).

## On a Mac
[install.sh](../install.sh) downloads this repo (no Git needed yet), unpacks it in a temporary folder and runs [install/install-mac.sh](install-mac.sh) from it, which takes the same steps in the same order, with the same questions, the Mac's way:
- if Apple's tools go in while it waits, it says so before it carries on, since their window can still be finishing;
- Git comes with Apple's command line tools, which macOS offers to install in a window of its own; GitHub's command line and Obsidian come from their own releases on GitHub, each checked against its checksum. There's no Homebrew, and nothing asks for your Mac's password;
- your copy goes in `~/ai-link-ail/<your brain's name>`, and the log in `~/ai-link-ail/_logs/install.log`;
- the brain gets its Mac parts, since [brain/](../brain/) is made for a Windows PC: the Mac runner's workflow, skill and note from [install/mac-brain/](mac-brain/), and its lines about the PC and PowerShell said for a Mac;
- the Mac runner runs as a LaunchAgent under your account, so your agent can do what you ask on your Mac while it's on and you're logged in, and it offers to keep the Mac awake on the charger.

The steps in plain words, to send someone: [install/START-HERE-MAC.txt](START-HERE-MAC.txt). GitHub's own Macs try it on each change ([the workflow](../.github/workflows/mac-installer.yml)).
