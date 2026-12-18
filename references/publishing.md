# Publishing reference (only after Gate F)

Ask the user before each outward step: creating the repo, pushing, enabling GitHub Pages,
changing repo description / topics. Ask whether the repo is public or private
(`gh repo create <name> --private` or `--public`); GitHub Pages on a private repo needs a paid plan.
Replace the `[TODO]` values and the placeholder `date-released` in `CITATION.cff`.

## Before the first commit

- Scan for secrets, local absolute paths, real emails and real personal data:
  `grep -rnE "(sk-|ghp_|AKIA|BEGIN [A-Z ]*PRIVATE KEY|/home/|/Users/|@gmail\.com)" --exclude-dir=.git .`
  Every hit must be either removed or documented as fictional.
- `.env` stays out of git; ship `.env.example` with placeholder values only.
- Add a `LICENSE` the user chose and a `CITATION.cff` (validate it, e.g. with `cffconvert --validate`).
- Copy `templates/.gitattributes` so generated HTML reports do not make GitHub label the repo as HTML.

## GitHub Pages (only if the user agreed)

- Put the published copies in `docs/`: `docs/index.html` (landing page linking the reports),
  `docs/report.html`, optional `docs/report.zh-TW.html`, figures, and an empty `docs/.nojekyll`.
- Pages source: branch `main`, folder `/docs`.
- After the push, open the live URLs and check that the reports and images are the new versions.

## Repo metadata (ask first)

- One-line description stating the question and that it is a personal experiment.
- Homepage = Pages URL. 4-8 topics (e.g. `llm-security`, `ai-agents`, `evaluation`, `ablation-study`).
- GitHub's language statistics can take a while to update after `.gitattributes` changes.
