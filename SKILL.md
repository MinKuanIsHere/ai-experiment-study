---
name: ai-experiment-study
description: Use when the user wants to do personal research on an AI, LLM or agent question through a small hands-on experiment and a written report - e.g. "does this guardrail / prompt / retrieval setup / tool policy / model actually help", "how often does the agent fail at X", "compare A and B", "I want to study X", or "turn this AI research idea into an experiment with figures, a README and an HTML report".
---

# AI Experiment Study

A workflow for **personal AI / agent research**: turn a question into a small,
honest, reproducible study and an academic-style write-up, in hours to days.

motivation → background check → scope → ablation design → labeled dataset →
one-command run → statistics → English README + HTML report → optional
Traditional Chinese version → optional publishing → next-study notes.

**Core principle: claim only what this experiment observed.** Anything else is
cited from checked sources or listed as a limitation. A small study with honest
scope is useful; a small study that overclaims is misleading.

Talk with the user in their language. Write artifacts in English first.
Keep `RESEARCH_LOG.md` updated at every gate.

## Gates

A 🔒 gate means: show the artifact, stop, and wait for explicit approval. Do not
continue past a gate on silence or on approval of an earlier gate. Record each
decision in `RESEARCH_LOG.md`.

| Gate | When | What the user approves |
|---|---|---|
| 🔒 A Intake | before any work | question, data size, time budget, system under test |
| 🔒 B Motivation | after phase 2 | the motivation figure and the source list behind it |
| 🔒 C Design | after phase 4 | README sections: scope, RQs, conditions, expected results |
| 🔒 D Abstract | after results exist | abstract draft (with the real numbers) |
| 🔒 E Translation | after English is final | whether to make zh-TW docs, and zh-TW test data |
| 🔒 F Publishing | before any push / repo creation / GitHub Pages | where and how to publish, public or private |

## Phase 0 - Intake (Gate A)

Ask these in one message before doing anything else:

1. **Question** - restate their idea as one sentence ("Does X reduce Y, and at what cost?") and ask them to confirm or correct it.
2. **Data size** - offer the tiers below and let them pick.
3. **Time budget** - how long they want to spend (half a day, one day, several days).
4. **System under test** - real API model (costs money, nondeterministic), local model, or deterministic mock (isolates the mechanism, cannot show real model behavior).
5. **Constraints** - API budget, hardware, anything off-limits.

| Tier | Samples | Rounds | Conditions | Typical time | Note to tell the user |
|---|---|---|---|---|---|
| Pilot | 20-40 | 3 | 2-3 | half a day | CIs ±0.2-0.3; shows direction, not size |
| Small | 50-150 | 3 | 3-4 | 1 day | enough to see large effects |
| Medium | 200-500 | 3-5 | 3-5 | 2-3 days | needed for small effects or per-category claims |

Pick the tier from the smaller of (data size, time budget) and say which one you chose.
Do not ask about publishing or translation here; those have their own gates.

After Gate A, create the project from the templates (layout below) and fill the
intake section of `RESEARCH_LOG.md`.

## Phase 1 - Background check

Spend at most ~10% of the time budget. Goal: know what already exists, so the
study tests something real and cites correctly.

- **The system under test**: read its official docs for the version you will run. List the built-in features related to the question, so the scope can say which ones were and were not evaluated.
- **Prior work**: 3-8 sources (papers, security advisories, vendor docs, benchmark pages) for the threats or failure modes in the motivation.
- **Check every source**: open it, confirm title, author, year and URL. Never cite from memory.
- Record sources in `RESEARCH_LOG.md`; they become the report's references.

## Phase 2 - Motivation (Gate B)

- List **threat or failure → mechanism → consequence** rows (3-6 rows).
- Mark each consequence **Observed** (this experiment can show it) or **Literature** (cited only, with its reference). Example: a mock model that echoes input cannot show what a successful prompt injection does, so that consequence is Literature.
- Edit `docs/motivation.svg`. Render it to an image and look at it before showing it.

## Phase 3 - Scope and architecture

- Edit `docs/architecture.svg`: components, data flow, where each condition's change acts.
- Write an **Evaluated / Not evaluated** list. Name exactly what was built. Example: "our custom rules running on framework F's hook API", not "framework F's guardrails", when F's built-in guardrails were not tested.
- State how variables are isolated (mock vs real model) and what that costs.

## Phase 4 - Design (Gate C)

- 2-4 research questions, each mapped to one metric.
- Ablation: C0 = baseline with nothing added; each later condition adds **one** change.
- Write **expected results** in the README before running anything.
- Define **validity gates**: checks that fail the run if the harness is broken (every cell present, baseline behaves like a baseline, rounds consistent when the system is deterministic).
- Fix a random seed. Choose metrics with `references/methodology.md`.
- Fill the Motivation, Scope, RQ, Design and Expected-results sections of `README.md`; that README is what Gate C approves.

## Phase 5 - Dataset

- Categories must include **negatives / benign controls**, otherwise false positives cannot be measured.
- Fill the dataset card in the README: origin (e.g. "LLM-assisted generation, reviewed and labeled by the author"), counts per category and language, labeling rule, known biases.
- Use obviously fictional PII (`0900-000-001`, `user@example.com`). Build fake secrets by string concatenation in code so scanners do not flag them, and say so in the README.
- Split off a **holdout** set (about 30%) whenever later iterations will tune the system. Never tune on holdout.
- English data first. Add zh-TW data only if Gate E says the question depends on language.

## Phase 6 - Implement and run

1. Implement `run_one()` in `scripts/run_trials.py` for the real system.
2. Run the offline selftest first: `bash scripts/run_experiment.sh --selftest-only`.
3. Run the whole study with one command: `bash scripts/run_experiment.sh`.
4. Record versions (framework, model, container image) into `results/versions.txt` (edit the environment block in `run_experiment.sh`).
5. Log each run (date, commit, gates passed, anything unusual) in `RESEARCH_LOG.md`.

Never edit a script while it is running. Call scripts through `bash` / `python3`.

## Phase 7 - Analysis

`scripts/make_report.py` computes the metrics, Wilson CIs, exact McNemar tests,
latency noise and validity gates. You add:

- **Error analysis**: for every miss and false positive in the final condition, put a cause into `error_causes.json` (paraphrase, encoding trick, rule too broad, judge error...).
- **Why not 100%** and **how to improve**, grounded in those causes.
- **Expected vs observed**: compare with the predictions written in Phase 4; do not rewrite the predictions.
- Generated wording (significance, latency noise) comes from the data. Do not hand-write it.

## Phase 8 - English README + HTML report (Gate D)

Required outputs: `README.md` and `results/report.html`. Follow `references/report.md`.

- Draft the abstract with the real numbers and CIs. **Gate D.**
- Fill `report_i18n.json` → `en`, then run `python3 scripts/make_report.py` until it prints no `[TODO]` warning.
- Open the report in a browser, screenshot it, and check for clipped labels, overlapping text and broken figures.

## Phase 9 - Traditional Chinese (Gate E, optional)

After the English version is final, ask whether to produce `README.zh-TW.md` and
`results/report.zh-TW.html`, and whether zh-TW test data is needed. Translate by
adding a `zh-TW` block to `report_i18n.json`; the script builds every language
present. Use left-aligned text for Chinese (justified text stretches).

## Phase 10 - Publishing (Gate F, optional)

Ask before creating a repo, pushing, or enabling GitHub Pages, and ask whether the
repo should be public or private. Then follow `references/publishing.md`.

## Phase 11 - Close-out

Fill the "Next studies" section of `RESEARCH_LOG.md`: open questions, candidate
next conditions (e.g. a built-in feature not evaluated this time), dataset gaps,
and the holdout check still owed. Tell the user the top 2-3 in order.

## Templates

`templates/` mirrors a finished project. Copy its contents into the new project root:

```bash
cp -r <skill-dir>/templates/. <project>/
```

```
<project>/
  README.md            study README skeleton (English)
  RESEARCH_LOG.md      gate decisions, sources, runs, deviations, next studies
  experiment.json      title, author, task type, conditions, rounds, seed
  report_i18n.json     all report prose, one block per language
  error_causes.json    sample id -> cause
  CITATION.cff  .gitattributes
  data/dataset.jsonl   sample format
  docs/motivation.svg  docs/architecture.svg   figure skeletons
  scripts/run_trials.py      runs condition x round x sample -> results/raw.csv (has a selftest mock)
  scripts/stats.py           Wilson CI, exact McNemar, percentiles, p-value formatting
  scripts/make_report.py     validity gates, summary.json / summary.md, HTML report per language
  scripts/run_experiment.sh  selftest -> run -> report in one command
  results/                   generated
```

## Common mistakes

| Mistake | Fix |
|---|---|
| Calling your own rules "framework X's guardrail" | Name what was built; list what was not evaluated |
| Presenting literature consequences as observed | Mark each consequence Observed or Literature |
| Citing a paper from memory | Open it and check title, author, year, URL |
| Reporting only point estimates on 10-30 samples | Always show the Wilson 95% CI |
| No benign samples | Add negatives; report FPR next to recall |
| Precision quoted as a general property | Precision depends on the share of positives; state that share |
| Tuning rules on the test set | Keep a holdout; report it separately |
| Rewriting the expected results after the run | Keep them; compare in the discussion |
| Latency difference smaller than round-to-round noise called a cost | Use the generated noise sentence |
| Hand-written "significant" | Use the generated McNemar sentence |
| Writing `p = < 0.001` or rounding 0.0625 to 0.062 | Use `fmt_p()` from `stats.py` |
| `<placeholder>` text in Markdown or HTML | Use `[TODO: ...]`; angle brackets get swallowed as tags |
| Editing `run_experiment.sh` mid-run | Wait for it to finish |
| Pushing, creating a public repo or enabling Pages without asking | Gate F |
| Translating before English is final | Gate E comes after Gate D |
