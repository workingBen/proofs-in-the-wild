# Evidence files

- `proofs-commit.txt`: the output of `git ls-remote https://github.com/workingBen/proofs HEAD` at install time, which is the Proofs commit this run tested.
- `plugin-marketplace-add.txt`: the output of `claude plugin marketplace add workingBen/proofs` in the clean config.
- `plugin-install.txt`: the output of `claude plugin install proofs@proofs` in the clean config.
- `times.txt`: the start and end time of each turn, plus the times the watchdog killed a hung `claude -p` process.
- `session-spec.json`: the final spec the session wrote for the working-log page (`pages/session.html` is built from it).
- `design-review-spec.json`: the spec the session generated with its `gen.py` for the design-review page (`pages/design-review.html`).
- `diff-vs-baseline.patch`: `git diff baseline-nextjs` on the run branch at close. It is the full change the design review built and PR #1 carried.
- `pr-qa-meta.json`: the session's input to `pr_qa_page.py`. It holds the PR's summary, tests line, recommendation and the six `human_findings` that appear on `pages/pr-qa.html`.
- `findings.json`: the machine stage of pr-qa, which is `pr_qa_findings.py --dir .proofs/pr-qa/pr-1` saved as a file. It says `clean` with zero findings because the session gave the script no layout measurements to check. The page shows six findings and "Look first" because `pr_qa_page.py` merges these (empty) machine findings with the human ones in `pr-qa-meta.json`. The two files do not contradict each other, but read alone, `findings.json` is misleading. This is logged as friction item 12.
