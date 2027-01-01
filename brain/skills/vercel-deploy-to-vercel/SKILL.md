---
name: vercel-deploy-to-vercel
description: "Traps when deploying to Vercel from a shell: which commands link a project by accident, preview against production, a no-account temporary deploy, team scope and blocked private-repo commits. Open before deploying or linking."
---

# Deploy to Vercel

Put a project on Vercel, by git push or the CLI. How you go about it is yours; `vercel --help` has the rest.

- **A preview unless production was asked for.** A push to the production branch (usually `main`) is a production deploy; `vercel deploy --prod` is the CLI's.
- **A project is linked** if `.vercel/project.json` or `.vercel/repo.json` exists (check both; `orgId` names the team).
- **In an unlinked folder don't probe** with `vercel project inspect`, `vercel ls` or `vercel link`: they prompt, or with `--yes` link it as a side effect. `vercel whoami` is safe anywhere.
- **To link a folder that has a git remote,** `vercel link --repo` matches by the remote. Plain `vercel link` matches by folder name and often misses.
- **With several teams** (`vercel teams list --format json`), pass `--scope <team-slug>` on every command; which team is the person's choice.
- `vercel deploy -y --no-wait` returns the URL at once; `vercel inspect <url>` gives the build's state. After a git push, `vercel ls --format json` has the URL.
- **No credentials and no way to log in:** `npx vercel@latest deploy [path] --temporary -y`. It deploys to a temporary production URL and prints a claim URL and expiry. Give the person all three; the claim link is not to be shared. Not for CI or a linked folder. https://vercel.com/docs/deployments/deploy-without-logging-in
- A sandbox that blocks the network needs `*.vercel.com` and `registry.npmjs.org` allowed.

## Blocked deploys
On Vercel's Hobby plan, a private repo's commits deploy only when their author is the account's owner; any other author (an agent's `noreply@anthropic.com`, a script's own email) is blocked, Git and CLI alike. Commit as the owner's GitHub noreply email in that repo, or deploy a copy without `.git` from the CLI.

Cut down on 31 Dec 2026 from [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/18e8440/skills/deploy-to-vercel), commit `18e8440`.
