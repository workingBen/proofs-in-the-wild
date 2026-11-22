# Report: Proofs 1.1.2 on Next.js, hand run

Run `nextjs-hand-20261121-2039`. A clean Claude Code session (Claude Code 2.1.330, claude-sonnet-5-5, isolated config, no user instructions or memory) ran Proofs `b53e27e` (1.1.2) against the Next.js demo app. Claude played a first-time developer: it typed plain requests, approved permission prompts and answered the review pages. Pages were in file mode, because the command-line session has no Artifact tool.

| Skill | Result | Notes |
|---|---|---|
| working-log | pass | It took 3 turns and 2 approvals before the first page appeared. |
| design-review | pass | 3 proposals were offered: 2 accepted and 1 kept as is. The build matched the picks and was checked at 1440, 390 and 360px. |
| pr-qa | pass (with intervention) | Before and after shots cover only the home page, the one page the diff touches. It needed no GitHub Actions. The developer gave two hints (T13, T14) that a real user would not know to give. |

Totals: 98 minutes of wall time, about 55 of them a hung turn (row 2 below). It took 16 turns, 10 of them approvals, cost $2.70, and used 13.4M tokens, 13.2M of them cache reads. PR #1 is closed and kept as the record.

## Problems, worst first

Each problem lists what happened, the evidence, and one proposed Proofs fix. No fixes are made to Proofs in this plan. Problems caused by the test rig are in `friction.md` under "Harness problems" and are left out here.

1. **Proofs needs approval to read its own files and run its own scripts.**
   - *What happened:* the first working-log request was denied nine times, because reads of the plugin's `reference/*.md` and example spec fall outside the project. Later, each script (`review_page.py`, `pr_qa_findings.py`, `pr_qa_page.py`, and a generated `gen.py`) needed its own approval. Ten of the sixteen turns were approvals. An interactive user gets the same pile of prompts.
   - *Evidence:* friction.md #2; `permission_denials` in transcript T1 to T3.
   - *Fix:* add a copy-paste "allow Proofs" block to the README install section, a `permissions.allow` entry covering the plugin folder and its scripts. Have every skill call its scripts through the plugin root path, so that one rule covers all of them.

2. **The skills assume a dev server that stays up between turns.**
   - *What happened:* the session started `npm run dev` in the background. The one-shot (`-p`) turn then never exited. When the turn was stopped, the server died with it, so every later turn had to start it again. pr-qa passed only after the developer said "finish in one turn".
   - *Evidence:* friction.md #1; interventions 1 and 3.
   - *Fix:* give design-review and pr-qa one capture helper that starts the server, waits for it, takes the screenshots and stops it, all in one step. It should work in headless and one-shot sessions and leave nothing running.

3. **The page self-checks never ran, because Playwright was missing.**
   - *What happened:* the `--smoke` check (tick, copy, reload, phone width) was skipped on all three pages. The session said so each time. It also wrongly claimed that headless Chrome can't render below 500px. The design-review page's phone layout stays unverified (screens/03 looks clipped).
   - *Evidence:* friction.md #3; screens/03-design-review-390.png.
   - *Fix:* let `--smoke` use the installed Google Chrome through Playwright's `channel: "chrome"`, so it needs only the small npm package and no browser download. Say in one line how to get it.

4. **The design review never looked at the running app.**
   - *What happened:* the "current page" images came from screenshots this test repo happens to commit. A normal project would not have them. The main finding, header overflow at 390px, was hedged as "by my arithmetic" until a later turn confirmed it.
   - *Evidence:* friction.md #4.
   - *Fix:* design-review always captures the current page from the running app. Committed screenshots may be used only when labeled as such, with their date.

5. **pr-qa's machine verdict says "clean" when nothing was measured.**
   - *What happened:* `findings.json` reports zero findings because no layout measurements were recorded. The page shows six findings from the session itself and says "Look first". Read on its own, `findings.json` misleads.
   - *Evidence:* friction.md #12; evidence/README.md.
   - *Fix:* `pr_qa_findings.py` reports "not measured" when there are no measurements.

6. **pr-qa's before-worktree setup needs guidance.**
   - *What happened:* the session planned to put the `main` worktree outside the repo. Next.js (Turbopack) also failed through a symlinked `node_modules`, so it needed a full `npm ci`.
   - *Evidence:* friction.md #5 and #6.
   - *Fix:* pr-qa puts the base worktree under `.proofs/` by default (git-ignored), and its docs say to install dependencies there rather than symlink them.

7. **The marketplace install clones over SSH.**
   - *What happened:* `marketplace add` used `git@github.com:...`. That worked here, but a user without GitHub SSH keys hasn't been tried.
   - *Evidence:* friction.md #10.
   - *Fix:* test the install with an HTTPS-only setup, and document the fallback if it fails.

8. **pr-qa recommended "Merge and push" for a PR its author never meant to merge.**
   - *What happened:* the recommended decision ignores what the user said about the PR.
   - *Evidence:* friction.md #5.
   - *Fix:* the recommendation takes the user's stated intent into account, or offers "Close without merging" when the PR says it is a demo.

9. **A working-log page used the British spelling "behaviour".**
   - *Evidence:* friction.md #11.
   - *Fix:* change the wording, and add a spelling check to the page builder's test.

Already being fixed elsewhere: every headless launch of the system Chrome on macOS leaves a 1.4 GB app copy behind. That is workingBen/proofs#28, which adds `--disable-features=MacAppCodeSignClone`.
