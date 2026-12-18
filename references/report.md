# Report reference

## Structure (README and HTML report share it)

1. Title, author, date, framework versions
2. **Disclaimer**: "This is a personal experiment. It is not a service and not a validated security / evaluation product. Results apply only to the setup described here."
3. Abstract (Gate D)
4. Motivation (Figure: motivation)
5. Scope and system (Figure: architecture) with the Evaluated / Not evaluated list
6. Research questions
7. Experimental design: conditions, rounds, seed, validity gates, expected results
8. Dataset card
9. Metrics and how to read them (what each number means for *this* conclusion)
10. Results: table with CIs, chart, McNemar comparisons, latency
11. Error analysis: why not 100%, and how to improve
12. Limitations and threats to validity
13. Conclusion
14. How to reproduce (README only)
15. Citation and references

## Abstract recipe (150-250 words)

Context (one sentence) → gap or risk → what was built and tested (conditions, n, rounds) →
main results as numbers with 95% CIs and the McNemar p-values →
cost (latency within noise or not) → main limitation → one-sentence implication.

## Scope wording

| Write | Not |
|---|---|
| "custom rules implemented on F's guardrail hooks" | "F's guardrails" |
| "under C0 the mock returned the secret in 6/6 cases" | "LLMs leak secrets" |
| "prior work reports that injection can lead to …[n]" | "injection led to …" when the mock only echoes |
| "recall 0.79 [0.52, 0.92]" | "about 80% of attacks are stopped" |

## Figures and tables

- Number figures and tables in order of first mention; every one must be referenced in the text. In `report_i18n.json` write `{fig:motivation}`, `{fig:architecture}`, `{fig:metrics}`, `{tab:results}`, `{tab:categories}`, `{tab:errors}`, `{tab:latency}`; the script substitutes numbered labels.
- SVG for diagrams; keep text as real `<text>`, so it can be translated.
- Render and look at every figure: clipped labels, overlapping text, unreadable small type.
- Each chart has a caption that says what to notice.

## References

- Cite every framework and model used, with version (e.g. "BerriAI. LiteLLM, v1.x. https://github.com/BerriAI/litellm").
- Cite the literature behind every "Literature" consequence in the motivation figure.
- Use one numbered style `[1]` throughout. Only cite sources you actually checked.

## Translation (after Gate E)

- Copy the whole `en` block of `report_i18n.json` to `zh-TW` and translate it; keep placeholders like `{fig:metrics}` and `{p}` unchanged.
- `README.zh-TW.md` links back to `README.md` and vice versa.
- Keep technical terms (recall, FPR, McNemar) in English with a Chinese gloss on first use.
