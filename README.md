# ai-experiment-study

An agent skill for **personal AI / agent research**: turn a question such as
"does this guardrail actually help?" or "how often does the agent fail at X?" into a
small, reproducible ablation experiment and an academic-style English README + HTML report,
in hours to a few days.

It works with any agent that reads the `SKILL.md` format (Claude Code, Codex, Hermes Agent, ...).
The agent reads [SKILL.md](SKILL.md); this README is for people.

## What it does

![ai-experiment-study workflow: 12 phases from intake to close-out, with six approval gates](docs/workflow.svg)

| Step | Output | You approve? |
|---|---|---|
| Intake: question, data size, time budget, system under test | `RESEARCH_LOG.md` | ✅ Gate A |
| Background check: system docs + prior work, every source opened | sources list | |
| Motivation: threat → mechanism → consequence (Observed / Literature) | `docs/motivation.svg` | ✅ Gate B |
| Scope: architecture, Evaluated / Not evaluated | `docs/architecture.svg` | |
| Design: research questions, ablation conditions C0 → Cn, expected results | `README.md` sections | ✅ Gate C |
| Dataset: labeled samples with benign controls, dataset card, holdout | `data/dataset.jsonl` | |
| Run: offline selftest, then one-command experiment | `results/raw.csv` | |
| Analysis: Wilson CIs, exact McNemar, latency noise, error causes | `results/summary.md` | |
| Report: academic-style English README + HTML report | `results/report.html` | ✅ Gate D |
| Optional Traditional Chinese version | `*.zh-TW.*` | ✅ Gate E |
| Optional publishing (public or private, GitHub Pages) | repo | ✅ Gate F |
| Close-out: next studies | `RESEARCH_LOG.md` | |

The agent stops at every gate and waits for you.

## Install

Clone once, then link it into each agent's skill directory:

```bash
git clone https://github.com/MinKuanIsHere/ai-experiment-study.git ~/.agents/skills/ai-experiment-study

ln -s ~/.agents/skills/ai-experiment-study ~/.claude/skills/ai-experiment-study            # Claude Code
# Codex reads ~/.agents/skills directly
ln -s ~/.agents/skills/ai-experiment-study ~/.hermes/skills/research/ai-experiment-study   # Hermes Agent
```

## Use

Describe the question to your agent, for example:

> I want to study whether adding an output filter to my RAG agent reduces secret leaks, and how many
> benign answers it breaks.

The skill triggers on requests like that, or invoke it by name (`/ai-experiment-study` in Claude Code).

## Repository layout

```
SKILL.md                 workflow the agent follows (gates, phases, common mistakes)
references/
  methodology.md         task types, ablation design, metrics, statistics, error analysis
  report.md              report structure, abstract recipe, scope wording, figures, translation
  publishing.md          pre-commit scan, LICENSE / CITATION, GitHub Pages, repo metadata
docs/workflow.svg        workflow figure shown in this README
templates/               copy-ready project skeleton (cp -r templates/. <project>/)
  README.md  RESEARCH_LOG.md  experiment.json  report_i18n.json  error_causes.json
  CITATION.cff  .gitattributes  data/  docs/  scripts/
```

The template scripts use only the Python standard library and support two task types:
`detection` (guardrails, detectors, classifiers: recall, FPR, precision) and `success`
(agent tasks, RAG answers, rubric-graded quality: success rate).

## Example

[litellm-guardrail-lab](https://github.com/MinKuanIsHere/litellm-guardrail-lab) is the study
this skill was distilled from: custom guardrail rules on a LiteLLM gateway, 3 ablation
conditions, 30 bilingual samples × 3 rounds, with a published HTML report.

## Updating the skill

Edit files here and commit. Agents read the linked directory, so changes apply on the next session.
After changing the templates, run the selftest on a scratch copy:

```bash
tmp=$(mktemp -d) && cp -r templates/. "$tmp"/ && (cd "$tmp" && bash scripts/run_experiment.sh --selftest-only)
```

## License

MIT, see [LICENSE](LICENSE).
