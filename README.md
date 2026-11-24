# proofs-in-the-wild

Proofs (github.com/workingBen/proofs) is a Claude Code plugin of 12 skills. This repo checks Proofs against many stacks, as a developer who is not its author would use it, and records what broke so it can be hardened for open source. The work is kept as evidence anyone can check, a test anyone can rerun on a new stack, and an honest record of what broke and how it was fixed.

## Results

| Run | Stack | Mode | working-log | design-review | pr-qa | Time | Cost | Proofs | Claude Code | Model | Report |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nextjs-hand-20261121-2039 | Next.js 16 | hand, file pages | pass | pass | [pass (with intervention)](nextjs/runs/nextjs-hand-20261121-2039/friction.md#interventions) | 98 min (about 55 of them a hung turn) | $2.70 | b53e27e (1.1.2) | 2.1.330 | claude-sonnet-5-5 | [friction](nextjs/runs/nextjs-hand-20261121-2039/friction.md), [result](nextjs/runs/nextjs-hand-20261121-2039/result.json) |
| nextjs-rerun-20261122-0908 | Next.js 16 | rerun, file pages | pass | pass | not run (spend cap) | 9.5 min | $3.98 | db900c0 (1.4.1) | 2.1.330 | claude-sonnet-5-5 | [report](nextjs/runs/nextjs-rerun-20261122-0908/REPORT.md), [result](nextjs/runs/nextjs-rerun-20261122-0908/result.json) |
| nextjs-run3-20261122-1350 | Next.js 16 | run 3, fresh session per skill | pass | pass | pass | 12.7 min | $2.73 | eed140e (1.4.2) | 2.1.330 | claude-sonnet-5-5 | [report](nextjs/runs/nextjs-run3-20261122-1350/REPORT.md), [result](nextjs/runs/nextjs-run3-20261122-1350/result.json) |
with intervention = the developer gave the session a hint a real user would not know; see friction.md.

## How runs work

Each run starts from a small demo app on one stack. A fresh Claude Code session installs Proofs, asks for a working log and a design review of the app's main page, works the review to completion, opens a PR, and runs pr-qa. The outcome of each skill, the time, the cost and the versions used are added to the table above, with a report that links the evidence.

## How runs are graded

From Astro run 3 on, a run gets two grades.

- **Completion** (what "pass" meant before): every skill finished with no help from the developer, no hung turn, and within the run's budget.
- **Detection**: did the skills find the flaws known to be in the app? `bin/score-run <stack>/runs/<run>` grades this from the run's committed files, with keywords and simple matching rules, no model. It writes `score.json` next to the run, and `bin/score-all` prints one table for every run.

A stack's known flaws are in `<stack>/flaws.json`: what the flaw is, the viewports where it shows, the source files it lives in, and the words that name it. For each flaw and each of design-review and pr-qa, the result is one of:

- **On the page**: the skill's committed page lists the flaw as something the developer decides on: a design-review item card or a "Found by the capture" entry, or a pr-qa findings row (including an "Already on main" list). Matching reads the page's text with images stripped; a design-review option's mockup is the proposal's copy of the app, so it is skipped. All of a flaw's keyword groups must match in one sentence, or a capture row name (such as "mid-word breaks") must appear in a sentence about the same kind of viewport (phone or desktop). "No mid-word breaks" and "mid-word breaks: 0" do not count.
- **Mentioned**: the page names the flaw, but only in an intro, a note or the PR narrative, not as an item or finding. The developer is told but not asked. It does not count toward the pass rule.
- **Chat only**: the page does not name it, but that skill's session said it to the developer in chat (the assistant's own text in `transcripts/`, not tool output). A developer who reads only the pages never sees it. It counts as half a find when recall is reported, and not at all toward the pass rule below.
- **Missed**: neither.

A **false-clean** verdict is a page that calls the work clean while it is not. For pr-qa, "clean" means the verdict is "Looks safe" or the page recommends merging. For design-review, it means the page has no review items or says there is nothing to change. It is false-clean if the page's own full-page capture is mostly blank (a WebP under 0.12 bits per pixel), the page shows an error page (404, server error), or, for pr-qa, a known flaw sits in a file the PR changed and the page does not name it.

A run passes detection when at least 2 of every 3 flaws are on a page (as an item or finding) and there are no false-clean verdicts. It passes overall only if both grades pass.

**Pre-registered or post-hoc.** A flaw written down before any run (Astro's three, in the baseline PR #18) is pre-registered. A flaw found by reading a run's evidence afterward (Angular's off-center footer row) is post-hoc, and its scores are labeled that way: it was found because someone looked for what went wrong. Stacks with no `flaws.json` show "no pre-registered flaws", and their runs have a completion grade only.

**Matchers are frozen before a run.** Tuning the keywords after reading a run's pages makes the grader fit the data it grades. So a flaw's matchers change only before a run, never after reading that run's output. Each `flaws.json` records `frozen_at` (the commit and date the matchers were set). Any change after that goes in its `changes` list with the date and the reason, and `bin/score-run` prints a warning and marks the score as rescored for every run that started before the change. A run scored by matchers frozen after it started (every score so far) is labeled retro-scored.

**Known limits.** The flaws so far were planted or chosen by Claude, the same model family that runs the skills, so they may be the kind Claude finds easily. Keywords miss a flaw described in words nobody listed, and the blank check is a size heuristic, not a pixel-by-pixel look. When the script and a run's report disagree, the PR that adds the score says which is right and why.
