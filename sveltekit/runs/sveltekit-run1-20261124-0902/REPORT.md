# Report: Proofs 1.6.3 on a SvelteKit app, one fresh session per skill (SvelteKit run 1)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.3 lets a first-time developer run all three skills on a SvelteKit app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review, with captures that really render at 390px and report overflow plainly
- commit + PR + pr-qa

1.6.3 has the fixes from Rails run 1:
- a page that overflows at 390 is recorded as a failure, and measuring continues
- design-review's mockup check catches mid-word breaks, and the build is checked at 1440 and at breakpoint widths
- the base-checkout install rule
- the two-variable `printenv` form
- no stray header separators on a phone

The run also watched whether the Node allow rules cover what a SvelteKit session types (`svelte-check`, `vite`, `npm run check`), and whether Vue run 1's two fixes that Rails could not test (the picker starts on the recommended variant; `@file:` paths) now get used.

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:**
- Proofs was installed from GitHub over HTTPS (`ev/plugin-marketplace-add.txt`): version **1.6.3**, commit `89f6d03` (`ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 48 rules), passed with `--settings` on every turn. The Node part has `npm install`, `npm ci --prefix .proofs/base/*`, `npm run check`, `npx svelte-check`, `npx svelte-check --tsconfig *` and both `printenv` forms. There is no rule for `vite` or `npm run dev`; `with_server.py` starts the server instead.
- Model `claude-sonnet-5-5`.
- The app was a fresh clone of `main` (`6525b93`) on branch `run/sveltekit-run1-20261124-0902`. Its packages were **not** installed (`npm ls` listed them as missing). I did not install anything for the session.
- The developer's messages are the same as in Rails run 1, word for word. The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #13."
- Times are Pacific.

## 2. Results

| Skill (own session) | Rails run 1 (Proofs 1.6.2) | SvelteKit run 1 (Proofs 1.6.3) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.20 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.21 |
| design-review | pass, 2 turns, 0 approvals, 5.7 min, est. $1.48 (no phone measurements) | **pass**, 2 turns, 0 approvals, 10.3 min, est. $3.08 |
| commit + PR + pr-qa | pass, 2 turns, 1 approval asked and not granted, 2.3 min, est. $0.42 | **pass**, 2 turns, 0 approvals, 4.0 min, est. $0.60 |
| Total | 5 turns, 1 approval, 0 hangs, about 8.7 min, est. $2.11 | **5 turns, 0 approvals, 0 hangs, 0 interventions, about 15.0 min, est. $3.89** |

**Verdict: all three skills pass, with no approvals, within the $5.00 cap.** Two things stop it from being clean. Three times, the capture photographed SvelteKit's 404 page instead of the home page, and once pr-qa's findings check called that "clean" (new problem 1). The session caught it every time, but only by looking at the screenshots. And design-review cost twice as much as on Rails.

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls.

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/13. It is left open and changes one file, `sveltekit/src/routes/(marketing)/+page.svelte`. Run PRs #2, #4, #7 and #10 are also still open; pr-qa listed them as "not requested".

**How each session went:**
- **A1 (working-log):**
  - It built `.proofs/pages/session.html` with an explicit `--out`, ran the self-check and `--smoke`, and opened it.
  - It first tried the Artifact tool, which does not exist in a headless session, then used the file and said so.
  - It named the session `sveltekit-run1` and the project "SvelteKit landing page" (from `CLAUDE.md`).
- **B1 (design-review):**
  - It saw `node_modules` was missing and ran `npm install` itself. The exact rule matched, so no approval was needed.
  - Its first `with_server.py --start "npm run dev -- -p 3311"` exited 4, because Vite has no `-p` flag. The retry with `--port 3311` was ready in 8.7 s.
  - The first "before" was SvelteKit's 404 page. `capture.cjs` joined the base `http://localhost:3311/` and the path `/` into `//`. The session noticed, fixed the path, captured again and said so in chat.
  - It measured the live page plainly: "Nothing scrolls sideways" at 1280 and 390, with 38 and 44 text runs below the size floor.
  - It built a 3-item page (hero, feature cards, "See it in Action"; 2 variants each, all recommending A), using 7 `@file:` mockup files.
  - It went through five rounds of rebuild, `--smoke` and review-page capture while it tuned the mockups. Smoke's mid-word check reported none. Then it opened the page.
  - Two read-only `sed`/`grep` commands were denied; it rephrased them without asking. That turn cost est. $1.45 and took 9.0 min.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): items 1 and 2 accepted as recommended, item 3 (the last) denied, as in earlier runs.
- **B2:**
  - It applied items 1 and 2: tech chips and a larger Github button, and the 18 features as a 3/2/1-column card grid.
  - It ran `npm run check` (rule matched; 0 errors, 0 warnings).
  - It captured the real page at **390, 784, 1040, 1280 and 1440**: no mid-word breaks and no sideways scroll at any width.
  - It said plainly that the text-size counts barely moved and that 8 cards still link to `/#`. 0 denials.
- **C1:** `git add -A`, commit, `git push -u origin HEAD` and `gh pr create` in one command, all matched by the `--commit` rules. 0 denials. It said it had not run the app in this session, which is true for a fresh session.
- **C2 (pr-qa):**
  - Its first command, `printenv PROOFS_PAGES PROOFS_BASE_DIR`, matched the new rule.
  - It made a base worktree, ran `npm ci --prefix .proofs/base/sveltekit` (matched) and captured both sides through `with_server` at 390, 784, 1040 and 1440.
  - Along the way it hit four snags and fixed each one itself:
    - the `-p` flag again
    - a pages file without a top-level `pages` key, which crashed `capture.cjs` with `TypeError: cfg.pages is not iterable`
    - both sides captured as the 404 page through `//`, which `pr_qa_findings.py` scored as "verdict: clean; 0 finding(s)"
    - a first page build of 29 KB with no images, which `--smoke` still passed
  - It caught the 404 from the screenshots and the server log (`[404] GET //`), set the path to `""` and redid both sides. It caught the empty page from its size.
  - The final page is 1.99 MB, verdict "Look first", with 8 findings. It points out that "Read the Docs" went from a 40 px button to a 24 px text link. In chat it recommended "merge and hold the push".
  - It ran `--smoke`, opened the page and removed the worktree.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The tech list under the headline is now a row of chips, with one large Github button and "Read the Docs" as a text link. The 18 feature cards are compact cards in a 3-column grid, so the page is 2,740 px tall at 1440 instead of 3,691 and 4,686 px at 390 instead of 7,967. `scrollWidth` equals the viewport at 390, 784, 1040, 1280 and 1440, before and after. I saw no mid-word breaks.

Other pages: `screens/design-review-page-*` and `screens/pr-qa-page-*` (both `scrollWidth` equal to the viewport at 1440 and 390). The pages themselves are in `pages/`.

## 4. Rails run 1's problems, and Vue's two untested ones

| Problem | Here | Evidence |
|---|---|---|
| 1. The capture threw away 390 numbers when the page really overflowed | **Not tested.** This page does not overflow at 390 (my `scrollWidth` 390; the session: "Nothing scrolls sideways"), so the new keep-measuring path never ran. No 390 capture was thrown away: B1, B2 and C2 all have 390 numbers. | `ev/summaryB1.txt`, `ev/summaryB2.txt`, `pages/pr-qa.html` |
| 2. Design-review built mid-word breaks without noticing | **Gone.** `--smoke` ran the mid-word measure on every mockup in B1 and found none. B2 checked the real page at 390, 784, 1040, 1280 and 1440 (the 1.6.3 breakpoint rule) and found no breaks. pr-qa's findings show none either. | `ev/summaryB2.txt`, `screens/app-after-1440.png` |
| 3. The base checkout could not install packages without an approval | **Gone (npm).** `npm ci --prefix .proofs/base/sveltekit` matched the rule; the base booted on its own packages. The Ruby form was not exercised. | `transcripts/turnC2.jsonl.gz` |
| 4. pr-qa's first `printenv` did not match its rule | **Gone.** `printenv PROOFS_PAGES PROOFS_BASE_DIR` matched (exit 1 only because both are unset). | `transcripts/turnC2.jsonl.gz` |
| 5. Stray "·" separators in the header at 390 | **Gone.** Both page headers wrap the project, session and repo onto their own lines with no separators. | `screens/pr-qa-page-390.png`, `screens/design-review-page-390.png` |
| Vue: picker started on Variant A even when B was recommended | **Still not tested.** Every item recommended Variant A again, which is also the first option. | `ev/pick-out.txt` |
| Vue: `@file:` paths resolved relative to the spec file | **Partly tested.** The spec used 7 `@file:` paths, all relative to the spec's folder, and all resolved ("check: ok"). The fallback to the working folder was never needed. | `pages/design-review.html` (spec not committed) |

**Node allow rules:** `npm install` (B1), `npm run check` (B2), `npm ci --prefix .proofs/base/*` (C2) and both `printenv` forms matched. No session typed `svelte-check` or `vite` on its own; the dev server only ran through `with_server.py`. The only denials were two read-only `sed`/`grep` commands in B1, which Claude Code itself flags, not the allow block.

Run PRs #2, #4, #7 and #10 were still open; pr-qa listed them as "not requested".

## 5. New problems, worst first

1. **`capture.cjs` builds `base + path` as plain text, so `http://localhost:3311/` and `/` become `//`. SvelteKit answers that with a 404 page, which gets captured and scored as if it were the real page.**
   - It happened three times: B1's "before", then both sides in C2.
   - In C2, `pr_qa_findings.py` gave the two 404 pages "verdict: clean; 0 finding(s)". Only the session's own look at the screenshots stopped a clean verdict on a page nobody had captured. Rails tolerated `//`, so earlier runs never saw this.
   - *Proposed fix:* build the address with `new URL(path, base)`. Record the main response's HTTP status and stop with a plain error ("`/` returned 404; this is not the page") when it is 400 or higher. Have `pr_qa_findings.py` refuse a "clean" verdict when any shot came from an error status.
2. **`pr_qa_page.py` quietly builds a page with no screenshots when the evidence folder in `meta.json` does not resolve, and `--smoke` passes it.**
   - The first build in C2 was 29 KB with no images and `{"ok": true, "problems": []}`. The session caught it only from the file size.
   - *Proposed fix:* resolve `dir` relative to `meta.json`, not the working folder. Stop with an error when a PR entry has no before or after shots. Make `--smoke` fail a PR card with zero images.
3. **Design-review cost twice as much as on Rails: est. $3.08 vs $1.48, and 10.3 min vs 5.7.**
   - B1 went through five rounds of rebuild, `--smoke` and review-page capture while it tuned the mockups. B2 cost est. $1.63 in 1.3 minutes, mostly from carrying B1's large context, screenshots included.
   - The run stayed under the cap at est. $3.89, but a bigger page could pass $5 on design-review alone.
   - *Proposed fix:* in the skill, capture the review page once after the mockups pass `--smoke`, not after each rebuild, and when looking, open only the cropped item that changed, not full-page shots.
4. **The dev-server start flag is guessed, not read.** B1 and C2 both started with `npm run dev -- -p <port>`, which Vite rejects (`with_server` exit 4), even though `CLAUDE.md` and the README say `--port`. It costs a round trip each time. *Proposed fix:* say in the capture house rules to copy the start command from the project's notes, and have `with_server.py` print the server log's last lines (it does) plus a hint when the log shows an unknown option.
5. **`capture.cjs` crashes with a stack trace on a malformed pages file** (`TypeError: cfg.pages is not iterable`). *Proposed fix:* check the file and say "the pages file needs a top-level `pages` list", with the example's path.
6. **Minor: pr-qa's chat recommendation does not match its page.** The page's verdict is "Look first", while the chat says "I recommend merging and holding the push". *Proposed fix:* have the chat reply quote the page's verdict word for word.

## 6. Harness problems (not Proofs)

- **Waiting on the turns:** my tool moved the first B1 wait (a 9-minute `waitturn.sh` loop) to the background after 3 minutes. After that I waited in foreground loops of under 3 minutes. The hang guard inside `evidence/turn.sh` (10 minutes idle, 25 per turn) was never hit, and I did not hand back while any turn was running.
- **`evidence/turn.sh` now writes Pacific times** (`date +%FT%T%z`) instead of UTC, so `ev/times.txt` and the friction notes are in Pacific.
- **The developer messages** were not in Rails run 1's committed files (stream-json leaves out the prompt). I took them word for word from that run's own session files in its config folder.
- **My before and after shots came from a separate copy** (`git archive` of the clone) on port 3399. Its `node_modules` was cloned from the baseline checkout, which has the same `package-lock.json`, so I never installed packages for the session. The after copy got B2's one changed file.
- **The privacy grep of the clone had three hits:**
  - `.proofs/capture/review.json`, a local path, moved out before session C
  - `.proofs/pages/home-design-review.html`, never committed (`.proofs/` is in `.git/info/exclude`)
  - `vue/runs/vue-run1-20261123-1242/pages/pr-qa.html`, already on `main`, the chance match Vue run 1 documented

  The committed copy `pages/design-review.html` has one hit, which sits inside base64 image data (I checked the surrounding characters). It is a chance match of the same kind. The transcripts (inside the `.gz` files), `ev/` and `evidence/` are clean, and the Mac username and local paths were replaced with `~`, `SCRATCH` and `PROJECT`.
- **`meta.json` stayed outside the clone** (written through `PIW_META`, `evidence/clean-claude`). Before session C, I moved `.proofs/capture/review.json` and `.proofs/server.log` out of the clone, as the brief says.
- **C1 used `git add -A`.** It picked up only the one app file, because `.proofs/` is excluded and `node_modules` is in the app's `.gitignore`.
- **Left behind:** PR #13 (open, by design), the clone with the session's `node_modules` in my scratch folder, and the run's config folder. No dev server was left on 3311, 3411 or 3399, and pr-qa's base worktree was removed.
