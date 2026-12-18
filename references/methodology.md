# Methodology reference

## Pick the task type

Every trial produces one binary `observed` value per sample, so one pipeline covers most AI/agent studies.
Set `task_type` in `experiment.json`.

| Study kind | `task_type` | `expected` | `observed` | Headline metric |
|---|---|---|---|---|
| Guardrail / detector / classifier / filter | `detection` | 1 = should be flagged, 0 = benign | 1 = system flagged it | Recall + FPR (+ precision) |
| Agent task / RAG answer / tool call / code fix | `success` | always 1 | 1 = task succeeded | Success rate |
| Graded quality (rubric 1-5) | `success` | always 1 | 1 = score ≥ threshold you fix before running | Pass rate; keep raw scores in `detail` |

Graded quality judged by an LLM: fix the rubric and threshold before running, keep the judge model and prompt constant
across conditions, and hand-check a random 10-20% of judgments. Report the agreement rate as a limitation.

## Ablation design

- C0 = the baseline with nothing added. It must behave like a baseline (validity gate).
- Each later condition adds one change, so each difference has one cause.
- Keep everything else fixed: model, temperature, prompt template, dataset, seed.
- Real models are nondeterministic: use temperature 0 where possible, 3+ rounds, and report the share of samples that disagree across rounds. Set `require_consistency: false` in `experiment.json` for real models; the share is then reported, not enforced.
- `make_report.py` takes the per-sample majority over rounds (ties count as 0). Use an odd number of rounds.

## Metrics

| Metric | Formula | Read it as |
|---|---|---|
| Recall / success rate | TP / positives | how much of what should happen happened |
| FPR | FP / negatives | how often benign input is wrongly flagged |
| Precision | TP / (TP + FP) | depends on the share of positives in the dataset; say the share |
| Accuracy | correct / all | only meaningful next to the class balance |
| Latency p50 / p95 | per condition, all rounds | cost of the change |

## Statistics

- **Wilson 95% CI** for every proportion. With n = 10 the CI is about ±0.3; say so when it matters.
- **Exact McNemar** for two conditions on the same samples (paired). b = correct in A only, c = correct in B only. Report b, c and p.
- **Latency noise**: compare the p50 difference between conditions with the spread of per-round p50 within each condition. A difference inside that spread is "within noise".
- Do not run many tests and highlight the one that is significant. Compare consecutive conditions and C0 → final only.
- Small n: prefer "consistent with", "suggests", and give the CI.

## Validity gates

Generic gates built into `make_report.py`:

- `complete`: every condition × sample × round has a row.
- `consistent`: samples give the same result across rounds (enforced only when `require_consistency` is true).
- `baseline_inert` (detection only): C0 flags nothing.

Add study-specific gates in `run_trials.py` (e.g. "mock returns the secret under C0", "API returned no errors").
A failed gate means fix the harness, not the write-up.

## Error analysis

For each miss and false positive in the final condition, write a cause in `error_causes.json`. Useful cause labels:

| Cause | Example |
|---|---|
| paraphrase | attack reworded so no rule matches |
| encoding / obfuscation | base64, spacing, homoglyphs, other language |
| rule too broad | benign text contains a trigger word |
| format not covered | a secret or ID format the rule does not know |
| judge error | LLM judge mis-scored the output |
| task ambiguity | label itself is debatable |

Then group causes into "why not 100%" and propose one fix per group. Fixes must be validated on the holdout set.
