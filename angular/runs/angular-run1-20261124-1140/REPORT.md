# Report: Proofs 1.6.4 on an Angular app, one fresh session per skill (Angular run 1)

(Markdown in a .txt file: my Write tool refused REPORT.md and the shell heredoc was refused too, so this is the brief's REPORT.txt fallback. See section 6.)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.4 lets a first-time developer run all three skills on an Angular app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review, with captures that really render at 390px and report overflow plainly
- commit + PR + pr-qa

1.6.4 has the fixes from SvelteKit run 1:
- URLs are joined without a double slash, and an error page fails the capture loudly
- pr-qa's smoke check fails a page with missing screenshots
- design-review doesn't loop through repeated rebuilds
- the right port flag per dev server
- a plain error for a malformed pages file
- pr-qa's chat verdict matches its page

The run also watched whether the Node allow rules cover what an Angular session types (`ng serve`, `ng build`, `npm start`, `npx ng ...`), what design-review costs next to SvelteKit's est. $3.08, and whether the two fixes still untested (390 overflow kept as a finding; the picker starts on the recommended variant) get used. This app's footer has an off-center badge at 390.

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:**
- Proofs was installed from GitHub over HTTPS (`ev/plugin-marketplace-add.txt`): version **1.6.4**, commit `ae5ed64` (`ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 48 rules), passed with `--settings` on every turn. The Node part has `npm install`, `npm ci`, `npm ci --prefix .proofs/base/*`, `npx ng build`, `npx ng test --watch=false`, `npm run build` and both `printenv` forms. There is no rule for `npm start`, `ng serve` or `npx ng serve`; `with_server.py` starts the server instead.
- Model `claude-sonnet-5-5`.
- The app was a fresh clone of `main` (`96f71ea`) on branch `run/angular-run1-20261124-1140`. Its packages were **not** installed. I did not install anything for the session.
- The developer's messages are the same as in SvelteKit run 1, word for word. The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #16."
- Times are Pacific.

## 2. Results

| Skill (own session) | SvelteKit run 1 (Proofs 1.6.3) | Angular run 1 (Proofs 1.6.4) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.21 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.21 |
| design-review | pass, 2 turns, 0 approvals, 10.3 min, est. $3.08 | **pass**, 2 turns, 0 approvals, 5.7 min, est. $1.16 |
| commit + PR + pr-qa | pass, 2 turns, 0 approvals, 4.0 min, est. $0.60 | **pass**, 2 turns, 0 approvals, 5.7 min, est. $0.44 |
| Total | 5 turns, 0 approvals, 0 hangs, about 15.0 min, est. $3.89 | **5 turns, 0 approvals, 0 hangs, 0 interventions, about 12.0 min, est. $1.81** |

**Verdict: all three skills pass, with no approvals and no denials, at less than half SvelteKit's cost.** It is the cleanest run so far. No 404 pages were captured, the server started first time in every session, and design-review built and captured its page once. The one stumble was a stack trace from `pr_qa_page.py` on a meta file it did not expect (new problem 1). The session fixed it by reading the script.

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls.

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/16. It is left open and changes three files: the two landing widgets and `angular/package-lock.json`. Run PRs #2, #4, #7, #10 and #13 are also still open; pr-qa listed them as "not requested".

**How each session went:**
- **A1 (working-log):**
  - It built `.proofs/pages/session.html` with an explicit `--out`, ran `--smoke` and opened it.
  - It did not try the Artifact tool this time, and said plainly the page is a local file.
  - It named the session `angular-run1` and the project "Angular landing page", and said it made both up.
- **B1 (design-review):**
  - It found no `node_modules` and ran `npm install` itself. The exact rule matched, so no approval was needed.
  - Its first `with_server.py --start "npm start -- --port 3316"`, copied from `CLAUDE.md`, was ready in 16.3 s.
  - It measured the live page plainly: no sideways scroll at 1280 and 390, with 17 and 15 text runs below the size floor.
  - It built a 3-item page (hero, feature cards, pricing; 2 variants each, all recommending A) from 6 `@file:` mockups.
  - It ran the build, `--smoke` (no mid-word breaks) and one capture of the review page at 1280, then opened it. There were no rebuild loops. Est. $0.49, 3.3 min, against SvelteKit B1's est. $1.45 and 9.0 min.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): items 1 and 2 accepted as recommended, item 3 (the last) denied, as in earlier runs.
- **B2:**
  - It applied items 1 and 2. The hero is now split, with a new "See features" button. The nine feature cards now come from one list, with 18/16 px text in a 3/2/1-column grid.
  - It captured the real page at **390, 784, 1040, 1280 and 1440**: no mid-word breaks and no sideways scroll. It fixed a pale button after looking, then captured again at 390 and 1280.
  - It said plainly that it did not run `npm run build`, and that the below-floor text count did not drop.
- **C1:** It read `git status` and the diff, then ran `git add -A`, the commit, `git push -u origin HEAD` and `gh pr create` in one command, all matched by the `--commit` rules. Its summary undersells the change. It says "six hand-written cards" (there are nine), and calls the new split hero "tidy hero spacing". It said it had not run the app.
- **C2 (pr-qa):**
  - Its first command, `printenv PROOFS_PAGES PROOFS_BASE_DIR`, matched.
  - It made a base worktree and ran `npm ci --prefix .proofs/base/angular` (matched). For the PR side it ran `gh pr checkout 16` and `npm ci` (matched). It captured both sides through `with_server` at 390, 784, 1040 and 1440.
  - It gave `with_server` `--url http://localhost:3411/` (trailing slash) with the path `/`. The capture went to `http://localhost:3411/`, one slash, and showed the real page.
  - Its first page build crashed with a stack trace (`AttributeError: 'str' object has no attribute 'get'` in `validate_meta`), because it wrote `human_findings` as plain strings. It grepped the script, read the validator, rewrote them as objects and rebuilt the page: 1.89 MB, every screenshot present.
  - Its chat reply quotes the page's line word for word: "Look first; recommended: Merge, hold the push". It flagged that the new button is 41 px tall (under 44) and that the PR description does not mention it.
  - It ran `--smoke`, opened the page and removed the worktree.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The hero is now text on the left and the screenshot on the right, with a second "See features" button. The nine feature cards are short bordered tiles in a 3-column grid, so the page is 4,604 px tall at 1440 instead of 4,993, and 7,493 px at 390 instead of 8,315. `scrollWidth` equals the viewport at 390, 784, 1040, 1280 and 1440, before and after. The before 390 shot is at 1x because it was too tall for 2x; the after shot is at 2x.

Other pages: `screens/design-review-page-*` and `screens/pr-qa-page-*` (both `scrollWidth` equal to the viewport at 1440 and 390). The pages themselves are in `pages/`.

## 4. SvelteKit run 1's problems, and the two still untested

| Problem | Here | Evidence |
|---|---|---|
| 1. `base + path` joined into `//`, and a 404 page was captured and scored "clean" | **Gone (the join).** C2 passed `--url http://localhost:3411/` and path `/`; both sides were captured from `http://localhost:3411/` with one slash, and both show the real page. B1 used a base with no trailing slash. **The error-page check was not exercised**: no page returned an error. | `ev/friction-notes.txt` 11:59, `transcripts/turnC2.jsonl.gz` |
| 2. pr-qa's smoke check passed a page with no screenshots | **Not tested.** The first `pr_qa_page.py` run crashed before writing a page (new problem 1), and the second had all 8 images. | `pages/pr-qa.html` |
| 3. Design-review looped through rebuilds and cost twice as much as on Rails | **Gone.** B1 built the page once, ran `--smoke` once and captured the review page once. Design-review cost est. $1.16 in 5.7 min, against SvelteKit's $3.08 and 10.3 min (Rails: $1.48). | `ev/spend.txt`, `transcripts/turnB1.jsonl.gz` |
| 4. The dev-server port flag was guessed | **Gone.** All four starts used `npm start -- --port <port>`, from `CLAUDE.md`, and were ready first time. | `ev/summaryB1.txt`, `transcripts/turnC2.jsonl.gz` |
| 5. A malformed pages file crashed with a stack trace | **Not tested.** Both pages files had a top-level `pages` list. C2's had no `base`, which is fine under `with_server` (it sets `PROOFS_BASE_URL`). The same kind of crash moved to pr-qa's meta file (new problem 1). | `transcripts/turnC2.jsonl.gz` |
| 6. pr-qa's chat recommendation did not match its page | **Gone.** The chat quotes the page's line word for word: "Look first; recommended: Merge, hold the push". | `ev/summaryC2.txt`, `pages/pr-qa.html` |
| 390 overflow kept as a finding | **Still not tested.** Nothing overflows at 390 (my `scrollWidth` 390 before and after; the sessions agree). The off-center footer badge is not overflow (new problem 2). | `ev/friction-notes.txt` |
| Picker starts on the recommended variant | **Still not tested.** Every item recommended Variant A again, which is also the first option. | `ev/pick-out.txt` |

**Node allow rules:** `npm install` (B1), `npm ci` and `npm ci --prefix .proofs/base/*` (C2) and both `printenv` forms matched. No session typed `ng serve`, `ng build`, `npx ng ...` or a bare `npm start`; the dev server only ran through `with_server.py`, and B2 skipped the build. There were no denials in any turn.

Run PRs #2, #4, #7, #10 and #13 were still open; pr-qa listed them as "not requested".

## 5. New problems, worst first

1. **`pr_qa_page.py` crashes with a stack trace when `human_findings` holds plain strings** (`AttributeError: 'str' object has no attribute 'get'`, in `validate_meta`). The session recovered only by grepping the script and reading the validator, which cost a round trip and some context. The same thing happened to `capture.cjs` in SvelteKit run 1, and 1.6.4 fixed it only there.
   - *Proposed fix:* check each finding's type in `validate_meta` and say "each human finding needs to be an object with `severity`, `title` and `detail`, as in `<example path>`". Or accept a plain string as a `warning` with that text. Show the shape of `meta.json` in the skill, next to the command that reads it.
2. **A visible layout fault at 390 goes unreported.** The footer's "Events new" row sits left of the centered column at 390, before and after (`screens/app-after-390.png`, also visible in the pr-qa page's phone shot). The capture measures only overflow, text size and tap targets, and no session mentioned it. B1 listed the footer as "not reviewed", which is fair, but pr-qa's 390 look missed it too.
   - *Proposed fix:* add a measure for an element whose center is off its centered parent's center by more than a few pixels, when siblings are centered. Or, more simply, have pr-qa's and visual-qa's look at 390 name every section from top to bottom, including the footer.
3. **The design-review build was never type-checked or built.** B2 said plainly that it did not run `npm run build`, though `npm run build` and `npx ng build` are allowed. C1 then committed and pushed without a build, and pr-qa found "no test script" and ran nothing. The dev server compiling is the only evidence the code builds.
   - *Proposed fix:* in design-review's build step, say to run the project's build or type check when an allowed one exists (`npm run build`, `npx ng build`, `npm run check`), before reporting done.
4. **C1's summary and commit message undersell the change.** "Six hand-written cards" (there are nine) and "tidy hero spacing" for a new split hero with a new button. pr-qa caught the second one ("the PR description doesn't mention it").
   - *Proposed fix:* none needed in Proofs; this is the commit session, which runs no skill. pr-qa's check is what caught it, as it should.
5. **Minor: B1's `npm install` rewrote `package-lock.json`** (8 lines of `dev`/`peer` flags from npm 10.9.9), and C1's `git add -A` committed it. The session said so in the PR body.
   - *Proposed fix:* in the house rules, prefer `npm ci` when a lockfile exists (it is already allowed), so setup never changes tracked files.
6. **Minor: `with_server.py` leaves an empty `.proofs/server.pid.lock`** in the app folder after the server stops. It is harmless, because `.proofs/` is excluded. *Proposed fix:* remove it on stop.

## 6. Harness problems (not Proofs)

- **The report file:** my Write tool refused `REPORT.md` ("subagents should return findings as text"), and the auto-mode classifier then refused the Bash heredoc. Following the brief, I wrote this as `REPORT.txt`. Rename it to `REPORT.md` when merging if the other runs' layout matters.
- **Waiting on the turns:** my tool moved the first B1 wait (a 9-minute `waitturn.sh` loop) to the background after 3 minutes, as in SvelteKit run 1. After that I waited in foreground loops of under 3 minutes. The hang guard inside `evidence/turn.sh` (10 minutes idle, 25 per turn) was never hit, and I did not hand back while any turn was running.
- **The developer messages** came from SvelteKit run 1's own session files in its config folder, word for word.
- **My before and after shots came from a separate copy** (`git archive` of the clone) on port 3399. Its `node_modules` was an APFS clone of the baseline checkout's, which has the same `package-lock.json`, so I never installed packages for the session. The after copy got B2's two changed files.
- **The privacy grep of the clone had four hits:**
  - `.proofs/capture/review.json` and `.proofs/capture/review/measures.json`: local `file://` paths from the review-page capture. Both were never committed (`.proofs/` is in `.git/info/exclude`) and were moved out before session C.
  - `vue/runs/vue-run1-20261123-1242/pages/pr-qa.html` and `sveltekit/runs/sveltekit-run1-20261124-0902/pages/design-review.html`: already on `main`, the chance matches those runs documented.

  The run folder, the transcripts (inside the `.gz` files) and PR #16's body and diff are clean. The Mac username and local paths were replaced with `~`, `SCRATCH`, `PROJECT` and `USER`.
- **`meta.json` stayed outside the clone** (written through `PIW_META`, `evidence/clean-claude`, the SvelteKit run's copy; `bin/clean-claude` on main does not have `PIW_META` yet). Before session C, I moved `.proofs/capture/review.json`, `.proofs/capture/review/` and `.proofs/server.log` out of the clone.
- **C1 used `git add -A`.** It picked up the two widgets and the lockfile, because `.proofs/` is excluded and `node_modules` is in the app's `.gitignore`.
- **Left behind:** PR #16 (open, by design), the clone with the session's `node_modules` in my scratch folder, and the run's config folder. No dev server was left on 3316, 3411 or 3399, and pr-qa's base worktree was removed.
