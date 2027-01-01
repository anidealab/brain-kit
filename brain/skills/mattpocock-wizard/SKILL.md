---
name: mattpocock-wizard
description: "A bash template for a wizard that walks a person through steps only they can do: opens each page, captures values, hides secrets, sets GitHub secrets and shows progress. Open when setting up keys, a third-party dashboard or a manual cutover by hand."
---

# A wizard for the person's own steps
A bash script that walks someone through a manual procedure, one stage at a time. [template.sh](template.sh) already does the progress, confirmations, URL opening (also from WSL), hidden entry, resuming and the closing summary. The stages are yours.

Copy it, and edit only below the `STAGES` marker: set `TOTAL_STAGES`, and keep every stage inside `run_wizard` with the last line `run_wizard "$@"; exit` (bash then reads the whole file first, so an edit mid-run can't break it).

Helpers: `banner "Title"`, `stage "Name"` (clears the screen), `say`, `step`, `note`, `warn`, `open_url URL`, `ask KEY "Prompt"`, `ask_secret KEY "Prompt"`, `write_env KEY "$VALUE"`, `set_secret NAME "$VALUE"`, `set_var NAME "$VALUE"`, `pause`, `confirm "Question"` (y/N), `finish`.

## Watch for
- **Keys:** `write_env` puts the value in `.env` (`ENV_FILE` changes the path), and the brain keeps no keys in files. Store them with `set_secret` or the host's own secret settings. The example stage writes a secret key to `.env`, so replace it.
- A re-run offers saved values only for keys in that file, so a value that went only to GitHub is asked for again.
- Without a signed-in `gh`, `set_secret` and `set_var` skip with a warning and list it at the end. It doesn't stop.
- `set_secret` names must match the `secrets.*` names in the repo's workflows exactly.
- `confirm` before anything that can't be undone.
- Don't run it yourself: it opens browsers and waits for typing. Check with `bash -n` (and `shellcheck`), and trace that each value lands where it should.
- Don't guess a dashboard's buttons. Check the current docs.

Cut down on 31 Dec 2026 from [mattpocock/skills](https://github.com/mattpocock/skills/tree/688f28b/skills/engineering/wizard), commit `688f28b`.
