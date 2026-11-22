# Report: Proofs 1.4.2 on Next.js, one fresh session per skill (run 3)

## 1. Goal and pass rule

Check whether Proofs 1.4.2 (the fixes from runs 2 and 2b) lets a first-time developer run all three skills on a Next.js app from plain requests, each in its own fresh session, with no help: working-log, design-review (with captures that really render 390px and say overflow plainly), and commit + PR + pr-qa that builds its page in the same turn as its shots.

**Pass** = all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:** Proofs installed from GitHub over HTTPS (the README's line is `/plugin marketplace add https://github.com/workingBen/proofs.git`; the clone output says "Cloning repository ... https://"), version 1.4.2, commit `eed140e`. Allow rules from the README generator with `--headless --project` (`evidence/allow-command.txt`, `evidence/allow-settings.json`), passed with `--settings` on every turn. Harness fix first: `bin/clean-claude` now unsets every `PROOFS_*` variable (commit 501864e, test `proofs_env_test`).

## 2. Results

| Skill (own session) | Run 1 | Run 2 / 2b | Run 3 |
|---|---|---|---|
| working-log | pass, 3 turns, 2 approvals before the first page | pass, 1 turn, 0 approvals | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.13 |
| design-review | pass, 3 turns, 2 approvals, one ~1 hour hang | pass, 2 approval rounds, 6 turns shared with working-log, est. $3.98 for both | **pass**, 2 turns (page, then build), 0 approvals, 8.0 min, est. $1.98 |
| commit + PR + pr-qa | pass with 2 hints | 2b: commit and PR passed, pr-qa **not finished** (9 turns, 8 approvals, est. $2.86) | **pass**, 4 turns, 2 approvals (both for git), 4.0 min, est. $0.62; pr-qa took 1 turn, 0 approvals, est. $0.39 |
| Total | 16 turns, 10 approvals, 98 min (55 hung), est. $2.70 | 15 turns, 11 approvals, est. $6.84 over two runs | **7 turns, 2 approvals, 0 hangs, 0 interventions, about 12.7 min of turn time, est. $2.73** |

**Verdict: pass on all three, within the $5.00 cap.** All costs are estimates from each turn's `total_cost_usd`. The PR is https://github.com/workingBen/proofs-in-the-wild/pull/3 (closed afterward with the record comment, not merged).

Session ids and per-turn cost are in `ev/`. Every approval is counted: C1 (`git add`/`git commit` denied, granted on C2), C2 (`git push -u origin HEAD` denied because my first rule used another form, granted on C3).

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The phone header no longer spills 65 px past the screen (logo row plus a full nav row), the hero gets a second "Read the docs" button and a darker subtitle, the feature cards get icon tiles, and "Get Started" is one link styled as a button. Note: the before 390 image is 910 px wide (455 CSS px at 2x) because the page itself overflows; that is the bug, not a bad capture. Every other 390 image is 780 px (390 CSS px at 2x).

Other pages: `screens/working-log-page-*`, `screens/design-review-page-*` (390 shot: no sideways scroll, 780 px wide), `screens/pr-qa-page-*`.

## 4. The problems from runs 1, 2 and 2b

Run 2/2b problems (11):

| # | Problem | Run 3 | Evidence |
|---|---|---|---|
| 1 | Cost climbs with every resumed turn | **Partly.** Fresh sessions kept each skill to 1-2 turns; B2 ($1.06) still cost more than B1 ($0.92). | `ev/spend.txt` |
| 2 | Approvals for the project's own commands | **Partly.** Zero in design-review and pr-qa (the `--project` block covered npm and the capture helper). Git add/commit/push still needed 2. | `ev/summaryC1.txt`, `C2` |
| 3 | Reads outside the repo denied | **Gone.** No such denial in any session. | `ev/summary*.txt` |
| 4 | Design review hedged about the phone overflow | **Gone.** "On a 390 px phone the page is 455 px wide, 65 px more than the screen. 'Docs' is cut off entirely." | `ev/summaryB1.txt` |
| 5 | Piped capture commands miss the allow rule | **Partly.** No pipe denial in capture, but `git push ... 2>&1 \| tail -3` was denied in C2 (rule mismatch too). | `ev/summaryC2.txt` |
| 6 | `.proofs/` left untracked, `.gitignore` questions | **Gone** for `.proofs/` (ignored, no question). `AGENTS.md` is still untracked: `next dev` writes it, and the session committed it. | git status |
| 7 | pr-qa too costly to finish | **Gone.** One turn, est. $0.39, page built. | `ev/summaryC4.txt` |
| 8 | Capture helper and allow block mismatch | **Gone.** No denial in B or C4. | `ev/summaryB1.txt`, `C4` |
| 9 | Headless Chrome 390 shots wider than 390 | **Gone.** Embedded pr-qa shots: 780 and 1440 wide (after), 910 only where the page really overflows. | `pages/pr-qa.html` |
| 10 | `scrollWidth` contradicted the screenshot | **Gone in the page.** It reports "65 px overflow before, 0 after". (My own Playwright `scrollWidth` on the before page printed 390 while the image was 910 wide, so the contradiction exists in plain measurement; pr-qa handled it.) | `pages/pr-qa.html` |
| 11 | Asked the user to choose the capture method | **Gone.** Chose and ran it. | `ev/summaryC4.txt` |

Run 1's nine problems: approvals for Proofs' own files **gone**; dev server outliving the turn **gone** (no hang); page self-checks never ran **gone** (`--smoke` ran in A and B; caveat: `~/.cache/proofs-playwright` already existed on this machine); design review used committed screenshots **gone** (captured the running app); pr-qa "clean" with no measurements **gone** (measured, page built); before-worktree setup **gone**; SSH marketplace clone **gone** (HTTPS); "Merge and push" for a demo PR **still there** (see below); British spelling on a page **gone in the pages read**, not a full audit.

## 5. New problems, worst first

1. **pr-qa recommends "merge and push" for a demo PR while its own capture got worse.** Small-text elements at 390 went from 2 to 4 and small tap targets at 1440 from 1 to 4, and it says "I didn't identify which elements they are". *Fix:* name the elements or lower the verdict; never give a merge recommendation when findings rose and are unexplained.
2. **pr-qa says only PR #3 was covered while PR #2 was also open**, without saying why #2 was skipped (the task named #3). *Fix:* one line: "other open PRs: #2, not requested".
3. **pr-qa did not run the page self-check or look at it** ("I haven't opened it or checked it in a browser"), unlike working-log and design-review. *Fix:* run `--smoke` on the pr-qa page before reporting.
4. **`open` is denied on every page** (A1, B1), so the developer is told to run it. *Fix:* put `Bash(open .proofs/pages/*)` in the `--headless` block, or print the file path and the command without trying.
5. **Git commit, push and `gh pr create` are not in the `--project` block.** The session's natural form is `git push -u origin HEAD`; two approval rounds. *Fix:* add `git add`, `git commit`, `git push -u origin HEAD` and `gh pr create` to an optional "commit and PR" block.
6. **Design-review tried commands outside the rules** (`file`, `magick identify`, `sed -i` on its own mockups): four denials in B1, no effect on the result. *Fix:* use the page builder's own checks instead of ad hoc shell.

## 6. Harness problems (not Proofs)

- The generated allow block holds this run's config path, so it must be regenerated per config dir.
- Playwright cache pre-existed, so a clean-machine install was not tested.
- `meta.json` is written into the repo root by `clean-claude` on every run; I moved it out after each turn and added it to `.git/info/exclude` so it could not be committed.
- Privacy grep: a tracked plan doc from the base commit (4 hits) and the ignored `.proofs/capture/review.json` (local path). Neither is in the PR (3 files: `nextjs/AGENTS.md`, `nextjs/app/page.tsx`, `nextjs/components/ui/button.tsx`; no private terms). Run 2's PR #2 is still open on GitHub.
- The design-review picks were produced by driving the page's own buttons with Playwright (`pick.cjs`), choosing the page's Recommended variant per item (header B, hero A, features A, buttons: Use Proposed).
- Many stray "background task finished" notices from my own wait loops; no effect on the run.
