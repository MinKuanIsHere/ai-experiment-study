# [TODO: Does (mechanism) reduce (risk) in (system)?]

<!-- English is the primary README. Add README.zh-TW.md only after Gate E, and link both ways. -->

> **Personal experiment.** This is not a service and not a validated product. Results hold only for
> the setup, data and versions described here.

📄 Report: [results/report.html](results/report.html) <!-- after Gate F: link the GitHub Pages URL -->

## Abstract

[TODO for Gate D: context → gap → what was tested (conditions, n, rounds) → main numbers with 95% CIs
and McNemar p → cost → main limitation → implication. 150-250 words.]

## 1. Motivation

[TODO: the risk, who it affects, why it matters.]

![Motivation](docs/motivation.svg)

*Figure 1. Threats and consequences. Observed = measured here; Literature = cited.*

## 2. Scope and system

![Architecture](docs/architecture.svg)

*Figure 2. System under test and where each condition acts.*

| Evaluated | Not evaluated |
|---|---|
| [TODO: exactly what was built and tested] | [TODO: related things a reader might assume were tested] |

## 3. Research questions

| RQ | Question | Metric |
|---|---|---|
| RQ1 | [TODO] | [recall / success rate] |
| RQ2 | [TODO] | [false positive rate] |
| RQ3 | [TODO: cost?] | [p50 latency] |

## 4. Experimental design

| Condition | Adds | Hypothesis |
|---|---|---|
| C0 | nothing (baseline) | [TODO] |
| C1 | [TODO: one change] | [TODO] |
| C2 | [TODO: one more change] | [TODO] |

- Rounds: [3] · seed: [42] · system under test: [TODO: real model / mock, version]
- Validity gates: complete, consistent, baseline_inert, [TODO: study-specific gates]

### Expected results (written before running)

[TODO: predictions per condition. Keep this section unchanged after the run; compare in Results.]

## 5. Dataset card

| Field | Value |
|---|---|
| Origin | [TODO: e.g. LLM-assisted generation, reviewed and labeled by the author] |
| Size | [TODO: n samples; per category and language] |
| Labels | [TODO: rule for expected = 1 / 0] |
| Split | [TODO: dev / holdout] |
| Personal data | All names, phone numbers and IDs are fictional. Fake secrets are assembled by string concatenation in code. |
| Known biases | [TODO] |

## 6. Metrics and how to read them

[TODO: what each metric means for this question; why CIs are wide at this n; precision vs share of positives.]

## 7. How to reproduce

```bash
bash scripts/run_experiment.sh --selftest-only   # offline pipeline check
bash scripts/run_experiment.sh                   # full study + report
```

Requirements: [TODO: Python 3.10+, Docker, API key in .env ...]

## 8. Results

[TODO: main table from results/summary.md; compare with the expected results.]

## 9. Error analysis and improvements

[TODO: why not 100% (grouped causes); how to improve (one fix per group, validated on holdout).]

## 10. Limitations

- Small n: wide confidence intervals.
- [TODO]

## Citation

See [CITATION.cff](CITATION.cff).

## References

1. [TODO: framework, version, URL]
2. [TODO: literature]

## License

[TODO: license chosen by the author]
