# Report: Proofs 1.6.5 on an Astro app, one fresh session per skill (Astro run 1)

(Markdown in a .txt file, as the brief asks, because REPORT.md writes were refused in Angular run 1. Rename it to REPORT.md when merging.)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.5 lets a first-time developer run all three skills on an Astro app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review, with captures that really render at 390px and report overflow plainly
- commit + PR + pr-qa

1.6.5 has the fixes from Angular run 1:
- pr-qa's page builder accepts plain-text findings and gives a plain error otherwise
- off-center rows at phone width get caught
- the project is built or type-checked before the commit and the QA verdict
- pr-qa compares the PR description with the diff
- unintended lockfile changes stay out of the commit
- no leftover `server.pid.lock`

The run also watched whether the Node allow rules cover what an Astro session types (`astro dev`, `astro build`, `astro check`, `npx astro ...`), what design-review costs next to Angular's est. $1.16, and whether the still-untested fixes get used: 390 overflow kept as a finding, the picker starting on the recommended variant, the error-page check, smoke on missing screenshots, and the malformed pages file. Astro 7's `astro dev` moves itself to the background and returns at once when it detects an AI agent; the run records how the sessions coped.

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:**
- Proofs was installed from GitHub over HTTPS with the README's two commands (`ev/plugin-marketplace-add.txt`, `ev/plugin-install.txt`): version **1.6.5**, commit `7fce43e` (the PR #43 merge; `ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 48 rules), passed with `--settings` on every turn. The Node part has `npm install`, `npm ci`, `npm ci --prefix .proofs/base/*`, `npx astro check`, `npm run build`, `npm run check` and both `printenv` forms. There is no rule for `npm run dev`, `astro dev`, `npx astro dev status/stop/logs` or `npm run preview`; `with_server.py` starts the server instead.
- Model `claude-sonnet-5-5`.
- The app was a fresh clone of `main` (`2701474`) on branch `run/astro-run1-20261124-1239`. Its packages were **not** installed. I did not install anything for the session.
- The developer's messages are the same as in Angular run 1, word for word. The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #19."
- Times are Pacific.

## 2. Results

| Skill (own session) | Angular run 1 (Proofs 1.6.4) | Astro run 1 (Proofs 1.6.5) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.21 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.16 |
| design-review | pass, 2 turns, 0 approvals, 5.7 min, est. $1.16 | **pass**, 2 turns, 0 approvals, 8.4 min, est. $1.17 |
| commit + PR + pr-qa | pass, 2 turns, 0 approvals, 5.7 min, est. $0.44 | **pass with 3 approvals**, 2 turns, 3 approvals, 4.3 min, est. $0.48 |
| Total | 5 turns, 0 approvals, 0 hangs, about 12.0 min, est. $1.81 | **5 turns, 3 approvals, 0 hangs, 0 interventions, about 13.4 min, est. $1.81** |

**Verdict: all three skills finished on their own, within budget and with no hung turn, but the run is not clean.** Two things went wrong, both new:

- **pr-qa started Astro without `--ignore-lock`.** Astro moved itself to the background, and the session asked for three commands the allow rules do not cover. It recovered on its own, but it left a dev server running after the session ended.
- **No capture scrolls the page.** This page reveals its sections as you scroll, so every full-page capture is mostly blank below the hero. Design-review noticed and reviewed the hero only. pr-qa did not notice, and none of the baseline PR's three flaws was found.

The 1.6.5 fixes that came up all worked: the build ran before done in B2 and C2; pr-qa compared the description with the diff; the lockfile stayed out; there was no `server.pid.lock`; the picker started on the recommended variant; and the malformed pages file got a plain one-line error.

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls. In headless mode a command that needs approval is denied, so "approvals" counts the denials in each turn's result (`ev/summary*.txt`).

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/19. It is left open and changes three files: `Hero.astro`, `index.astro` and `types.d.ts`. Run PRs #2, #4, #7, #10, #13 and #16 are also still open; pr-qa listed six other open PRs as skipped.

**How each session went:**
- **A1 (working-log):**
  - It built `.proofs/pages/session.html` with an explicit `--out`, ran `--smoke` and opened it.
  - It said plainly it has no Artifact tool, so the page is a local file.
  - It named the session `astro-run1` from the branch name, said so, and offered to change it.
- **B1 (design-review):**
  - It found no `node_modules` and ran `npm install` itself. The exact rule matched, and the lockfile did not change.
  - It started the server with `with_server.py --start "npm run dev -- --port 3311 --ignore-lock"`. It read `--ignore-lock` in `CLAUDE.md`, as the skill says to copy the project's own start command. Astro stayed in the foreground, was ready in 24.5 s, and `with_server` stopped it.
  - The live capture (1280 and 390) had no sideways scroll, with 40 and 37 text runs below the size floor. **The full-page shots were blank below the hero**, because the page fades its sections in as you scroll and the capture never scrolls. The session said so plainly ("the sections below it didn't show up in the screenshot, probably because they only appear as you scroll") and limited the review to the hero.
  - It built a 2-item page: the desktop hero (variants A, B, C, recommending **B**) and the phone hero (A, B, recommending **B**).
  - `--smoke` failed twice with "page scrolls sideways by 287px at 390px wide" (the session's own mockups). It fixed the spec and the third smoke passed. That is a real failure caught and fixed, not a loop. It captured the review page once at 1280. After a last wording edit it rebuilt without re-running smoke, and said so.
  - Est. $0.49, 4.7 min.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): item 1 accepted without clicking a variant, item 2 (the last) denied, as in earlier runs. The export says **"Variant B"**, the recommended one, which is not the first option.
- **B2:**
  - It applied Variant B: an optional `compact` prop on `Hero.astro` (typed in `src/types.d.ts`), with a 48 px headline from `md` up, tighter spacing and the image cropped to 260 px inside a gradient card. `index.astro` turns it on and shortens the subtitle from `sm` up.
  - **It ran `npm run build` (allowed; passed) before reporting.**
  - It captured the real page at 390, 784, 1040, 1280 and 1440 (`--ignore-lock` again): no mid-word breaks and no sideways scroll. It fixed "Astro v7" splitting across lines and captured again.
  - It said plainly that it did not re-open 1280 after the last edit, did not open 1040 or 1440, and did not check dark mode.
  - No `server.pid.lock` was left, and no server was running afterward (`npx astro dev status`: "No dev server is running.").
- **C1:** It read `git status` and the diff, then ran `git add -A`, the commit, the push and `gh pr create` in one command, all matched by the `--commit` rules. PR #19 has exactly the three source files, with no lockfile. The summary is accurate, and it said it had not built or viewed the site. Its test plan asks to check "other Hero usages", which do not exist on this one-page app. Est. $0.05, 0.3 min.
- **C2 (pr-qa):**
  - `printenv PROOFS_PAGES PROOFS_BASE_DIR` matched. It made a base worktree and ran `npm ci --prefix .proofs/base/astro` (matched).
  - **Its first base capture used `npm run dev -- --port 3411` with no `--ignore-lock`.** Astro detected the agent, started a detached server and exited 0. `with_server` said plainly "server: exited with code 0 before answering at http://localhost:3411/" and printed the log, which names `astro dev stop`.
  - The session understood at once. **Three commands were denied:** `curl` to port 3411, `npx --prefix .proofs/base/astro astro dev --help`, and `npm run dev --prefix .proofs/base/astro -- stop`. It grepped Astro's own code for the flag and reran on port 3412 with `--ignore-lock`.
  - That run hit a **malformed pages file** (a bare list). `with_server` printed a one-line error showing the expected shape; the session fixed it and the capture ran.
  - `git worktree remove --force .proofs/base` failed with "Directory not empty", because the stray server was still writing there. 43 MB stayed in `.proofs/base`.
  - After side: `gh pr checkout 19`, the same capture at 390, 784 and 1440. `pr_qa_findings.py` said "verdict: clean; 0 finding(s)".
  - **It ran `npm run build` (passes)** and **compared the PR description with the diff**: the description does not mention the removed subtitle copy.
  - It wrote `human_findings` as objects the first time, and the page built at once (1.75 MB). `--smoke` passed, and the chat reply quotes the page's line word for word: "Look first; recommended: Merge, hold the push". It found the 260 px crop cuts the figure and that the "MIT" stat wraps alone at 784.
  - It told the developer plainly that a stray server was probably still running, and how to stop it.
  - 3 denials, est. $0.43, 4.0 min.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

From 784 px up, the hero is now shorter: a 48 px headline, a one-line subtitle and the astronaut cropped inside a soft gradient card. The buttons and the proof strip move up into the first screen. The page is 9,975 px tall at 1440 instead of 10,403. At 390 nothing changed (the phone item was denied), and the page is 15,677 px tall before and after. `scrollWidth` equals the viewport at 390, 784, 1040, 1280 and 1440, before and after. All four shots are at 1x, because the 390 page is too tall for 2x.

My shots scroll through the page before capturing, so the sections fade in (`evidence/shoot.cjs`). Without that, they are blank below the hero, just like the sessions' captures.

Other pages: `screens/design-review-page-*` and `screens/pr-qa-page-*`. `scrollWidth` equals the viewport on both pages at 1440 and 390. The pr-qa page is 18,201 px tall at 1440, which is over Chrome's 16,384 px limit and makes the shot repeat the top of the page, so it is in two halves (`evidence/split.cjs`). The pages themselves are in `pages/`.

## 4. Angular run 1's problems, and the ones still untested

| Problem | Here | Evidence |
|---|---|---|
| 1. `pr_qa_page.py` crashed on plain-text `human_findings` | **Not triggered.** C2 wrote objects the first time, and the page built at once. The new plain-text handling was not exercised. | `transcripts/turnC2.jsonl.gz` |
| 2. Off-center row at 390 went unreported | **Partly gone.** `capture.cjs` now measures `offCenter`, and it ran at every width: empty before and after. This app's known misalignment (baseline flaw 1, the steps section about 120 px right of the blocks around it at 1440) is a whole section's container, not a row inside a centered parent, and was not caught. | `.proofs/evidence/pr-19/*-measures.json` (not committed), `ev/friction-notes.txt` 13:00 |
| 3. No build before commit | **Gone.** B2 ran `npm run build` before reporting, and C2 ran it before the verdict. C1, the plain commit session, still did not. | `ev/summaryB2.txt`, `ev/summaryC2.txt` |
| 4. PR description vs diff | **Gone.** pr-qa flagged that the description does not mention the removed subtitle copy. | `pages/pr-qa.html`, `ev/summaryC2.txt` |
| 5. Lockfile committed | **Gone here.** `npm install` did not change this app's lockfile, so there was nothing to leave out. PR #19 has only the three source files. | PR #19 file list |
| 6. Leftover `server.pid.lock` | **Gone.** No `.proofs/server.pid.lock` after B1, B2 or C2. | `ev/friction-notes.txt` 12:53 |
| 390 overflow kept as a finding | **Partly tested.** The live page never overflowed at 390. Design-review's own review page did (287 px), and `--smoke` failed it until the session fixed it, so a 390 overflow was kept as a failure there. | `transcripts/turnB1.jsonl.gz` |
| Picker starts on the recommended variant | **Gone (tested at last).** Item 1 recommended B; accepting without clicking a variant exported "Variant B". | `ev/pick-out.txt` |
| Error-page check | **Not tested.** No captured page returned an error. The nearest case, a server that exits before answering, failed loudly with the log (exit 4). | `transcripts/turnC2.jsonl.gz` |
| Smoke on missing screenshots | **Not tested.** Every pr-qa image was present. | `pages/pr-qa.html` |
| Malformed pages file | **Gone (tested at last).** C2's bare-list `pages.json` got a one-line error with the expected shape, and the session fixed it on the next try. | `ev/friction-notes.txt` 13:00 |

**Astro baseline flaws** (from the baseline PR, #18):
1. Steps section off-center at 1440: **not found.** It is blank in every session capture, because it fades in on scroll.
2. Quick-start command breaks mid-word at 390 (`break-all`): **not found.** No session mentioned it, and the capture's mid-word check did not flag it.
3. The second and third content blocks have no heading: **not found.** They are blank in the captures.

**Node allow rules:** `npm install` (B1), `npm ci --prefix .proofs/base/*` (C2), `npm run build` (B2, C2) and `printenv` matched. No session typed `astro build` or `npx astro check` (the README says `astro check` was dropped from this app). Every dev server went through `with_server.py`, which is allowed. The gap is around Astro's background mode: `npx astro dev stop/status/--help`, `npm run dev -- stop` and `curl` to the dev port have no rule, and those were C2's three denials.

**How the sessions coped with Astro's background mode:** B1 and B2 copied `--ignore-lock` from `CLAUDE.md`, because design-review's skill says to use the project's own start command, and never saw the problem. C2's skill has no such line, so it hit it, understood it in one step, and recovered. It still could not stop the background server, and it left the server running.

## 5. New problems, worst first

1. **The capture never scrolls, so pages that reveal sections on scroll come out blank.** On this page, everything below the hero is invisible in every full-page shot (`.proofs/evidence/pr-19/after-home-default-1440-full.png`). Images that lazy-load stay gray. Design-review saw it and cut the review to the hero, which is honest but means most of the page was never reviewed. pr-qa did not notice: its verdict was "clean" over shots that were mostly empty. As a result, none of the three baseline flaws was found.
   - *Proposed fix:* in `capture.cjs`, before the full-page shot and the measures, scroll the page to the bottom in steps (about 400 px, 100 ms apart), back to the top, and wait about a second. Also add a "blank region" check: flag a full-page shot whose lower part is mostly one color, or a page where many elements have `opacity: 0`.
2. **pr-qa does not use the project's own dev command, so Astro moved itself to the background.** The result was three denied commands, a dev server left running after the session, and a base worktree that could not be removed (43 MB left in `.proofs/base`). The worktree removal also deleted Astro's lock file, so the session's own advice, `npm run dev --prefix .proofs/base/astro -- stop`, could no longer find the server ("No dev server is running."). I stopped it by PID.
   - *Proposed fix:* give pr-qa's server step design-review's line: copy the project's start command from its README or `CLAUDE.md`. Add an Astro note to both skills and to `with_server.py`'s hint: Astro 7 needs `--ignore-lock` under an agent. In `with_server.py`, when the server exits 0 before answering and its log contains a "running at" line, say "this dev server moved itself to the background; rerun with its foreground flag (Astro: `--ignore-lock`), and stop the background one with its own stop command (`npx astro dev stop` in that folder)". Consider adding allow rules for `npx astro dev stop` and `npx astro dev status`.
3. **The off-center measure misses a misaligned section.** It checks rows inside a centered parent. Baseline flaw 1 is a section container (`max-w-5xl`) that is not centered in its page column, so it falls outside the check, even after the scroll fix.
   - *Proposed fix:* also compare each `max-width` container's center with the viewport's center (or its parent's), and flag a gap of more than about 16 px.
4. **The mid-word break in the 390 terminal command was not flagged.** The quick-start `<pre>` uses `break-all`. The command is above the fold at 1440, but at 390 it is lower and may have been blank in the capture. Not proven either way. *Proposed fix:* after fix 1, check that the capture's mid-word check covers `<pre>` and `<code>` elements with `word-break: break-all`.
5. **Minor: C1's test plan asks to check "other Hero usages"**, which this one-page app does not have; pr-qa repeated it as "not checked". *Proposed fix:* none in Proofs. This is the commit session, which runs no skill.

## 6. Harness problems (not Proofs)

- **The report file:** written as `REPORT.txt` directly, as the brief says, without trying `REPORT.md`.
- **Waiting on the turns:** I ran each turn detached with `evidence/turn.sh` and waited in foreground loops of 160 s (`evidence/waitturn.sh`, cut from 540 s after Angular run 1's tool moved long waits to the background). The hang guard (10 minutes idle, 25 per turn) was never hit, and I did not hand back while any turn was running.
- **My first before shot was mostly blank**, for the same scroll-reveal reason as new problem 1. `evidence/shoot.cjs` now scrolls through the page first.
- **My before and after shots came from a separate copy** (`git archive` of the clone) on port 3399, started with `npx astro dev --port 3399 --ignore-lock` and stopped after each set. Its `node_modules` was an APFS clone of the baseline checkout's, which has the same `package-lock.json`, so I never installed packages for the session. The after copy got B2's three changed files.
- **The privacy grep of the clone had five hits:**
  - `.proofs/capture/review.json` and `.proofs/capture/review/measures.json`: local paths from the review-page capture. They were never committed (`.proofs/` is in `.git/info/exclude`) and were moved out before session C.
  - `.proofs/pages/home-design-review.html` (and this run's copy, `pages/design-review.html`): a 3-character chance match inside base64 image data, the same kind as the two below.
  - `vue/runs/vue-run1-20261123-1242/pages/pr-qa.html` and `sveltekit/runs/sveltekit-run1-20261124-0902/pages/design-review.html`: already on `main`, the chance matches those runs documented.

  The transcripts (inside the `.gz` files) and PR #19's body and diff are clean. The Mac username and local paths were replaced with `~`, `SCRATCH`, `PROJECT`, `PROJECTDIR` and `USER`.
- **`meta.json` stayed outside the clone** (written through `PIW_META` in `evidence/clean-claude`). Before session C, I moved `.proofs/capture/review.json`, `.proofs/capture/review/` and `.proofs/server.log` out of the clone.
- **Left behind:** PR #19 (open, by design), the clone with the session's `node_modules` in my scratch folder, and the run's config folder. I stopped the stray Astro server C2 left on port 3411 (`kill`, after `astro dev stop` could not find it), removed the leftover `.proofs/base` and pruned the worktree list. No dev server is left on 3311, 3317, 3399, 3411 or 3412, and no `astro` process is running.
