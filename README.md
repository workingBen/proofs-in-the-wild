# proofs-in-the-wild

Proofs (github.com/workingBen/proofs) is a Claude Code plugin of 12 skills. This repo checks Proofs against many stacks, as a developer who is not its author would use it, and records what broke so it can be hardened for open source. The work is kept as evidence anyone can check, a test anyone can rerun on a new stack, and an honest record of what broke and how it was fixed.

## Results

| Run | Stack | Mode | working-log | design-review | pr-qa | Time | Cost | Proofs | Claude Code | Model | Report |
|---|---|---|---|---|---|---|---|---|---|---|---|

## How runs work

Each run starts from a small demo app on one stack. A fresh Claude Code session installs Proofs, asks for a working log and a design review of the app's main page, works the review to completion, opens a PR, and runs pr-qa. The outcome of each skill, the time, the cost and the versions used are added to the table above, with a report that links the evidence.
