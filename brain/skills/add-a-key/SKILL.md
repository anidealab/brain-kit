---
name: add-a-key
description: "How to get a key or token that only the owner can make (a service's API key, a GitHub token) into the one place it lives with a single command they paste: the page that makes it opened for them, the key read in hidden and handed straight to this brain's GitHub Actions secrets or a site host's secret settings, then a check that it works. Use whenever a job needs a new key."
---

# Getting a key from the owner in one command
One paste puts any key where it lives, for any service: a GitHub token, a site host's key, whatever a job needs ([the starting rules](../../knowledge/decisions/the-brain/{KIT_ISO}-starting-rules.md)).

The secrets gate in the core still holds: a key never goes in a file, a commit or a message, and never in a chat, and the owner is the one who adds it. This keeps to that and costs them one paste. It's the "give the owner a command" default for keys: no clicking through GitHub's settings.

## Any key for the brain's jobs
**First, check it isn't there already:** the keys table in [keys and accounts](../../knowledge/systems/keys-and-accounts.md#keys) lists every key the brain has. Agents often forget a key the owner gave weeks ago and ask for it again.

[add-api-keys.ps1](add-api-keys.ps1), beside this skill, puts a key into this brain's GitHub Actions secrets from a PowerShell window, for any service (on a Mac, `add-api-keys.sh` does the same from Terminal, with the same options: the my-mac skill's "Keys on a Mac"): it knows none of them, so the command you give the owner says which key. Fill in the parts for the job, and give them this to paste:
```
powershell -ExecutionPolicy Bypass -File "<brain's folder>\<repo name>\skills\add-a-key\add-api-keys.ps1" -Secret OPENAI_API_KEY -Page "https://platform.openai.com/api-keys" -Tell "Sign in, press Create new secret key, and copy it." -Prefix "sk-" -Check "https://api.openai.com/v1/models"
```
Fill `<brain's folder>` from [the PC's note](../../knowledge/systems/my-pc.md), on its "The brain's folder on this PC" line: it's `C:\ai-link-ail` as the installer makes it, and a PC set up before brain update 13 has `C:\AI-Brain-Link` and keeps it (a brain cloned somewhere else has its own folder there). The script signs `gh` in first if it has to, opens `-Page`, prints `-Tell`, reads the key hidden, and saves it under `-Secret` in the GitHub Actions secrets of the repo that folder syncs with. It's safe to run again: a key already there is replaced.
- **What to fill in:** only `-Secret` is needed: the name jobs will use, in capitals, usually the service's own (`OPENAI_API_KEY`). The rest help: `-Page`, the exact page that makes the key; `-Tell`, what to press there, plainly; `-Prefix`, how its keys start (comma-separated for more than one), so a wrong paste stops; `-Check`, a URL that answers 401 to a bad key, sent the key as `Authorization: Bearer <key>` (or in the header `-Header` names). Look the page, the start and the check up in the service's docs; leave out any you aren't sure of. One key a command: for two, give two commands. A key that comes in two parts (an ID and a secret) is two secrets and two commands: say in each `-Tell` exactly where that part starts and stops (a pasted ID with a space in it is usually the rest of a command line), have the owner check both said Success, and make sure both names are in the secrets (`gh secret list`) before a job uses them, since a job with only one sees half a key.
- **If PowerShell says the file isn't there,** the owner's copy hasn't caught up with GitHub (Obsidian Git syncs it while Obsidian is open; without Obsidian, any job on the PC runner catches it up): have them open Obsidian for a minute, start any `pc-run.yml` job, or give them `git -C "<brain's folder>\<repo name>" pull`.
- **Not through the PC runner:** the sign-ins and the key's page need the owner's browser, and a job can't read what they type.
- Then add the key's row to the keys table in [keys and accounts](../../knowledge/systems/keys-and-accounts.md#keys): the service, its secret name, whose account, what it's been tested to do with the date, and what it's for, never the value; and a check for it in [key-checks.json](key-checks.json) (below). Jobs that run through GitHub Actions, the PC runner's included, can use it from then on.

## Any other key, the same way
When a key doesn't go in this brain's GitHub secrets, or needs more than one page (a GitHub token with a pre-filled page, a site host's key), write a short script that does everything except what only a person can do, in this order:
1. **Install what it needs** if it's missing (`winget install -e --id GitHub.cli` and the like), and sign in to the service the first time, with its own tool's browser sign-in.
2. **Open the page that makes the key, pre-filled** where it can be (below), with `Start-Process <url>`, and print the one or two choices the link can't make, plainly: "Under Repository access, choose Only select repositories and pick X."
3. **Read the key hidden:** `Read-Host -AsSecureString`, turned into text only in memory, trimmed, and checked by how it starts (`github_pat_` for a fine-grained GitHub token), so a wrong paste stops with a plain message.
4. **Hand it straight to where it lives** (below), then clear the variable. Never a file, the clipboard, a log, the screen or chat.
5. **Check it works** without printing it: the service answers, a test call goes through. Then say what to tell the agent.
6. **Make it safe to run again:** it replaces an old key rather than stopping at "already exists", so a failed try is fixed by pasting the same command again.

Save it in the brain beside the job it's for, push it, and give the owner the same kind of command, with the path in their copy. Write it for Windows PowerShell 5.1, in plain ASCII, and call `npx.cmd` and the like, not `npx`, so the script policy can't block them; its traps are in the [windows-powershell skill](../windows-powershell/SKILL.md). Before handing it over, parse it on the owner's PC with a job through the runner (`[Management.Automation.Language.Parser]::ParseFile`, the [my-pc skill](../my-pc/SKILL.md)).

## Pre-filled pages
- **A GitHub fine-grained token:** `https://github.com/settings/personal-access-tokens/new?name=...&description=...&expires_in=none&contents=write`. From GitHub's docs ("Managing your personal access tokens", checked 26 Oct 2026), every parameter is optional:
  - `name`, up to 40 characters, and `description`, up to 1,024; URL-encoded, with `+` for spaces;
  - `target_name`: the owner, a user or an organisation; the signed-in account if it's left out;
  - `expires_in`: 1 to 366 days, or `none`; 30 days if it's left out;
  - any permission, by its name, set to `read`, `write` or `admin`, joined with `&`: `contents=write&pull_requests=read`. `write` includes `read`.
  - **Which repositories it reaches can't be pre-filled,** so the script says which one to pick. Give a token the fewest repos and permissions it needs.
- **Another service:** look for a documented pre-fill link before relying on one. Without one, open the exact page for making the key and say which buttons to press.

## Checking the keys
The "Check keys" workflow (`.github/workflows/check-keys.yml`, [check-keys.py](check-keys.py)) runs every week and by hand, and adds what it printed to the check log beside the keys table (`knowledge/systems/keys-check-log.md`), which the weekly tidy-up reads. It reads the name of every secret in this brain's GitHub secrets (`toJSON(secrets)`, so it needs no extra token), makes one free, read-only call per key from [key-checks.json](key-checks.json), and writes "answers", "refused" or "not in the secrets" with the date into the keys table's Last check column, and any secret without a row into the table's list of new ones. It never prints a key or what a service answered (some services repeat part of a key in an error). It only shows that a key is alive, not what it may do: that goes in Can do, from a real job. Run it before telling the owner a key is dead, and after they add one.

**A new key's check** is one line in key-checks.json, under its secret name. Pick a call that costs nothing: a "who am I", a token verify, or a list. The shapes, all in the script's opening comment: `{"url": "...", "auth": "bearer"}` (the default; or `"token"`, `"key"`, `"basic"`, or `"header:X-Api-Key"` for the key alone in that header), a list of URLs to try in turn, `"dead_if"` for a service that answers 200 to a bad key, `"alive_if"` for one that answers 401 to a real key without the right permission, `{"kind": "imap", "host": "...", "user": "..."}` for a mailbox password, `{"kind": "google-service-account"}`, `{"kind": "github-app", "id_secret": "NAME"}`, or `{"skip": "why"}` for a secret with nothing to call (an email list, a webhook signing secret).

## Where it goes
- **A key for the brain's own jobs** goes in this repo's GitHub Actions secrets: `gh secret set NAME --repo <owner>/<repo> --body $key`. `gh` is a real program, so the key reaches GitHub exactly.
- **A live site's runtime key** goes in its host's secret settings, as a copy: hosts can make a key write-only (Vercel's "sensitive"), so a key kept only there can never be read back, and moving the site to a new host means making every key again. So the original goes in this repo's Actions secrets too (above), and a workflow copies it to the host. The copy goes in through the host's own tool, but never with the key on a command line: on Windows, `npx.cmd`, `vercel.cmd` and the like run through cmd.exe, which changes `^ & | < > %` in an argument without a word (a password once reached a site changed that way). On Vercel, use [set-vercel-env.mjs](set-vercel-env.mjs), beside this skill, with the key in an environment variable: `$env:ENV_VALUE = $key; node set-vercel-env.mjs <project> <NAME>`, then `Remove-Item Env:ENV_VALUE`. Then deploy again so the site picks it up.
- **A key a Claude session needs directly** (rare: jobs use the Actions secret): the owner adds it to the session's environment settings with the same name, as [keys and accounts](../../knowledge/systems/keys-and-accounts.md) says.

## When it goes wrong
- **A key that works can still be on the wrong account:** its check passes, but the account is in the wrong country or someone else's, and a key with few permissions can't say so. When the account's owner or country matters, ask for a key with the read permission that shows it, and check it the moment the key lands.
- **When a step says it failed,** check what it changed before running it again: a set-up step once set a key, then failed while tidying up and said the key hadn't gone in.
- **A token for a second GitHub account:** `gh auth login --web` signs in whatever account the browser is on, and git on the PC follows `gh`. Open the sign-in in a private window (`$env:GH_BROWSER = 'cmd /c start msedge --inprivate'`), check whose token it got with `gh api user`, and end with `gh auth switch` back to the owner's main account.
