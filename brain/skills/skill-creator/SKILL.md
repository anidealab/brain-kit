---
name: skill-creator
description: "Writing and testing a skill: what goes in SKILL.md and its description, how to revise it from feedback, and the scripts for test runs, a results viewer, trigger tuning and packaging. Open when writing a skill, or testing one that has a right answer."
---

# Skill creator
Making a skill and finding out whether it helps. How you write it is yours. What belongs in a brain skill is in [saving a way of working](../brain-spec/saving-a-way-of-working.md). The test loop below is deliberately not used here unless a skill has a right answer or is used a great deal.

## Creating a skill

### Write the SKILL.md
- A folder with `SKILL.md` (front matter `name` and `description`, then the body), with `scripts/`, `references/` (read as needed) and `assets/` (used in output) if wanted.
- Three levels load at different times: name and description are always in context; the body when the skill triggers (under 500 lines is ideal); other files only when opened, and scripts can run without being read.
- The `description` is what triggers it: say what it does and when to use it, all of it there rather than in the body. Claude tends to under-use skills, so make it a little pushy.
- A file over 300 lines wants a table of contents. Several variants (AWS, GCP, Azure) want one reference file each, so only the relevant one is read.

### Writing Style
Explain why a thing matters instead of heavy-handed MUSTs. Keep it general, not tied to the examples you had. Draft, then read it with fresh eyes.

## Improving the skill

### How to think about improvements
- **Generalise from the feedback.** You're testing on a few examples, and the skill has to work on many more. Instead of fiddly, overfitted changes or tight MUSTs for a stubborn problem, try another framing or metaphor.
- **Keep it lean.** Read the run transcripts, not just the outputs: cut whatever makes the model waste time.
- **Explain the why.** ALWAYS or NEVER in capitals is a yellow flag.
- **Bundle repeated work.** If every test run wrote the same helper script, put it in `scripts/`.

## Test loop (only for a skill with a right answer, or one used a lot)
Run each test prompt twice at the same time, with the skill and without it (or against a copy of the old version, taken before editing).

### Test Cases
Each is a folder under `evals/` in the skill. Copy the templates from [references/schemas.md](references/schemas.md), which is strict. Leave an existing `evals/evals.json` as it is.
```
evals/<case-name>/          # lowercase-with-hyphens
  prompt.md                 # run settings, then the user's task
  case.yaml                 # the name, and what a good result looks like
  graders/                  # one file per assertion; a placeholder until there are some
  files/                    # inputs, if any
```

The viewer and scripts need this layout:
```
<name>-workspace/iteration-1/<case>/eval_metadata.json   # eval_name, prompt, assertions
<name>-workspace/iteration-1/<case>/with_skill/{outputs/, grading.json, timing.json}
<name>-workspace/iteration-1/<case>/without_skill/        # or old_skill/, same contents
```
- Keep case folder names the same between iterations: the viewer matches by path. More than one run of a configuration goes in `with_skill/run-1/`, `run-2/`.
- `timing.json` (`total_tokens`, `duration_ms`) comes only from the sub-agent's finishing notice. Save it then or it's lost.
- `grading.json` has an `expectations` list with exactly `text`, `passed`, `evidence`. Other names break the viewer.
- From this folder: `python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>` makes `benchmark.json` and `benchmark.md`.
- `python eval-viewer/generate_review.py <workspace>/iteration-N --skill-name <name> --benchmark <workspace>/iteration-N/benchmark.json` serves the results on port 3117 and collects `feedback.json`. With no display, add `--static <file.html>`; `--previous-workspace` shows the last round beside this one.

## Tuning when it triggers
About 20 realistic queries, half that should trigger and half near misses that shouldn't, saved as `[{"query": "...", "should_trigger": true}]`. Claude only opens a skill for work it can't easily do itself, so make them substantial. `assets/eval_review.html` lets a person edit them (replace `__EVAL_DATA_PLACEHOLDER__`, `__SKILL_NAME_PLACEHOLDER__`, `__SKILL_DESCRIPTION_PLACEHOLDER__`).

```bash
python -m scripts.run_loop --eval-set <queries.json> --skill-path <skill> \
  --model <this session's model id> --max-iterations 5 --verbose
```
It needs the `claude` command. Each query runs 3 times each round, so it's hundreds of real model runs: paid use needs the owner's go. It holds out 40% and picks `best_description` by the held-out score.

## Packaging
`python -m scripts.package_skill <skill-folder>` (needs PyYAML) makes a `.skill` file. It checks the front matter first: description under 1,024 characters with no `<` or `>`.

Cut down on 31 Dec 2026 from Anthropic's skill-creator.
