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
