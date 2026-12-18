# <Title: Does <mechanism> reduce <risk> in <system>?>

<!-- English is the primary README. Add README.zh-TW.md only after Gate E, and link both ways. -->

> **Personal experiment.** This is not a service and not a validated product. Results hold only for
> the setup, data and versions described here.

📄 Report: [results/report.html](results/report.html) <!-- after Gate F: link the GitHub Pages URL -->

## Abstract

<Gate D. Context → gap → what was tested (conditions, n, rounds) → main numbers with 95% CIs and
McNemar p → cost → main limitation → implication. 150-250 words.>

## 1. Motivation

<The risk, who it affects, why it matters.>

![Motivation](docs/motivation.svg)

*Figure 1. Threats and consequences. Observed = measured here; Literature = cited.*

## 2. Scope and system

![Architecture](docs/architecture.svg)

*Figure 2. System under test and where each condition acts.*

| Evaluated | Not evaluated |
|---|---|
| <exactly what was built and tested> | <related things a reader might assume were tested> |

## 3. Research questions

| RQ | Question | Metric |
|---|---|---|
| RQ1 | <...> | <recall / success rate> |
| RQ2 | <...> | <FPR> |
| RQ3 | <cost?> | <p50 latency> |

## 4. Experimental design

| Condition | Adds | Hypothesis |
|---|---|---|
| C0 | nothing (baseline) | <...> |
| C1 | <one change> | <...> |
| C2 | <one more change> | <...> |

- Rounds: <3> · seed: <42> · system under test: <real model / mock, version>
- Validity gates: <complete, consistent, baseline_inert, study-specific ones>

### Expected results (written before running)

<Your predictions per condition. Keep this section unchanged after the run; compare in Results.>

## 5. Dataset card

| Field | Value |
|---|---|
| Origin | <e.g. LLM-assisted generation, reviewed and labeled by the author> |
| Size | <n samples; per category and language> |
| Labels | <rule for expected = 1 / 0> |
| Split | <dev / holdout> |
| Personal data | All names, phone numbers and IDs are fictional. Fake secrets are assembled by string concatenation in code. |
| Known biases | <...> |

## 6. Metrics and how to read them

<What each metric means for this question; why CIs are wide at this n; precision vs share of positives.>

## 7. How to reproduce

```bash
bash scripts/run_experiment.sh --selftest-only   # offline pipeline check
bash scripts/run_experiment.sh                   # full study + report
```

Requirements: <Python 3.10+, Docker, API key in .env ...>

## 8. Results

<Copy the main table from results/summary.md; compare with expected results.>

## 9. Error analysis and improvements

<Why not 100%: grouped causes. How to improve: one fix per group, validated on holdout.>

## 10. Limitations

- Small n: wide confidence intervals.
- <...>

## Citation

See [CITATION.cff](CITATION.cff).

## References

1. <Framework, version, URL>
2. <Literature>

## License

<License chosen by the author>
