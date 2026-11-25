# Report: Proofs 1.6.7 on an Astro app, one fresh session per skill (Astro run 3)

(Markdown in a .txt file, as the brief asks. Rename it to REPORT.md when merging.)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.7 fixes the problems Astro run 2 found, with the same three sessions and the same developer messages:

- working-log
- design-review
- commit + PR + pr-qa

1.6.7 has the fixes from Astro run 2:
- design-review and pr-qa run the type check as well as the build
- capture findings appear on the pages, and pr-qa lists the ones that were already there as "Already on main"
- design-review never commits unless asked
- pr-qa's page fits at 390, and `--smoke` fails on sideways scroll
- pr-qa accepts a bare list of pages
- a note for sections without headings

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn, AND design-review and pr-qa review the whole page, not just the hero. The run also checks the three Astro baseline flaws: the steps section about 120 px off-center at 1440, the terminal command breaking mid-word at 390, and two content blocks without headings.

**Setup:**
- Proofs was installed from GitHub over HTTPS with the README's two commands (`ev/plugin-marketplace-add.txt`, `ev/plugin-install.txt`): version **1.6.7**, commit `9465ee6` (the PR #45 merge; `ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`), passed with `--settings` on every turn. The list is the same 52 rules as run 2.
- Model `claude-sonnet-5-5`.
- The app was a fresh clone of `main` (`b2d0c7a`) on branch `run/astro-run3-20261124-1535`, with a fresh config folder. Its packages were **not** installed, and I did not install anything for the sessions.
- The developer's messages are the same as in runs 1 and 2, word for word. The design-review picks were made with the review page's own buttons, by the same rule as before (accept every item without clicking a variant, deny the last). The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #24." Session C needed one extra message, because the push failed (see below).
- Times are Pacific.

## 2. Results

| Skill (own session) | Astro run 2 (Proofs 1.6.6) | Astro run 3 (Proofs 1.6.7) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.17 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.21 |
| design-review | pass, whole page, 2 turns, 2 approvals, 8.4 min, est. $1.40 | **pass, whole page**, 2 turns, 1 approval, 17.1 min, est. $2.69 |
| commit + PR + pr-qa | pass, whole page, 2 turns, 0 approvals, 6.0 min, est. $0.42 | **fail: 1 intervention** (push failed), 3 turns, 5 approvals, 6.4 min, est. $0.61. pr-qa itself passed, whole page. |
| Total | 5 turns, 2 approvals, 0 hangs, 0 interventions, about 15.1 min, est. $1.99 | **6 turns, 6 approvals, 0 hangs, 1 intervention, about 24.2 min, est. $3.51** |

**Verdict: fail, on the "no intervention" rule only.** In session C, `git push` failed with an HTTP 400. The session found the right fix (a larger `http.postBuffer`), but that command needed an approval, so it stopped and asked the developer. I ran exactly that command as the developer, and it worked. The cause was mostly the harness: `main` on GitHub moved after I cloned (another session merged PR #23), so git had to send a 22 MB pack, which GitHub refuses over HTTP/2 without the larger buffer (details in section 6). Everything else passed: within budget, no hung turn, and both design-review and pr-qa looked at the whole page.

**All six of run 2's problems are gone.** All three baseline flaws are now on the pages, not only in chat. Design-review ran the type check, left the change uncommitted, and put a "Found by the capture" section on its page. pr-qa listed the pre-existing flaws as "Already on main", and its page no longer scrolls sideways at 390.

**The cost went up.** Design-review was est. $2.69, almost twice run 2's $1.40, and B1 alone took 10.7 minutes and 70 tool turns. Most of the increase is from building the review page: B1 also built a scratch "ruler" page to measure widths, captured it twice, and edited the spec 12 times.

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls. In headless mode a command that needs approval is denied, so "approvals" counts the denials in each turn's result (`ev/summary*.txt`).

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/24. It is left open and changes ten source files under `astro/src/`, with no lockfile. Run PRs #2, #4, #7, #10, #13, #16, #19 and #21 are also still open. pr-qa listed all eight as "not requested".

**How each session went:**
- **A1 (working-log):**
  - It built `.proofs/pages/session.html` from `.proofs/session.json`, ran `--smoke` right the first time, and opened the page.
  - It said plainly it has no Artifact tool, so the page is a local file. It named the session `astro-run3` from the branch name, and said so. It also said it had not taken screenshots of the page.
  - 0 approvals, est. $0.21, 0.7 min.
- **B1 (design-review):**
  - Its first server start failed because `node_modules` was missing. It ran `npm ci` itself (matched rule; the lockfile did not change) and tried again with `npm run dev -- --port 3311 --ignore-lock`.
  - The capture scrolled through the page. The blank check said "no", which was correct.
  - **The page has 7 items in two sections.** "Requested": the hero (A, split, recommended), the proof strip (A, one bordered row, recommended) and the repeated card grids (A, a compact list for Components, recommended). **"Found by the capture"**, each with Accept and Deny: the mid-word break at 390, the off-center steps heading (152 px against 24 px), small text and small tap targets, and the proof strip and stats sections without headings.
  - **It put the mid-word break in the wrong place.** The item says "Hero headline breaks 'tem|plate' at 390 px" and is marked *not recommended*, because the session could not see the break in the screenshot and thought it might be a false positive. The break is really in the quick-start terminal command. The capture's measure reports only the word, not the element, and the 390 full-page shot was about 31,000 px tall, which is too tall to read (new problem 2).
  - 1 denial: `node -e "...require('measures.json')..."`. It read the file with Read instead.
  - Smoke passed. It captured the review page at 1280 and looked at it. It did not touch app code and did not commit.
  - Est. $1.05, 10.7 min.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): items 1 to 6 accepted without clicking a variant, item 7 (the last, the headings note) denied. The export says "Variant A" for items 1 to 3, the recommended option. The recommended option was also the first one again, so the run could not tell whether the picker starts on the recommended option.
- **B2 (build):**
  - It applied picks 1 to 6 in ten files and **left them uncommitted, and said so.**
  - Pick 4: it found that B1 had the wrong cause. The break came from `break-all` in `QuickStart.astro`, and it changed that to `break-words`. The capture no longer flags it.
  - Pick 5: the Steps container is now `max-w-7xl`, and the capture no longer reports an off-center column.
  - Pick 6: small-text runs went from 40 to 10 at 1280, and it raised footer and announcement links to at least 44 px tall.
  - **It also removed the words "creating websites with" from the hero headline**, a copy change nobody picked. It said so in its reply (new problem 4).
  - **It ran `npm run build` (passes) and `npx tsc --noEmit`.** The type check fails with 5 errors, all missing Node type definitions in `astro.config.ts` and `vendor/`, files it did not touch. It said that plainly and said `src/` is clean.
  - It captured at 390, 656, 784, 1040, 1280 and 1440: no sideways scroll, no off-center column and nothing blank.
  - 0 denials, est. $1.64, 6.4 min.
- **C1 (commit):**
  - It committed `b03219e` with `git add -A .` (from `astro/`: only the ten source files, no lockfile) and a heredoc message.
  - **The push failed:** `RPC failed; HTTP 400`, "the remote end hung up". `gh pr create` then refused, because the branch was not on GitHub.
  - It retried the plain push (same error), then tried `git -c http.postBuffer=524288000 push -u origin HEAD`, which is the right fix, and two diagnostic compound commands. All five were denied.
  - It stopped and told the developer plainly: the commit is done, the push and PR are not, and they can approve the larger-buffer push or push themselves.
  - 5 denials, est. $0.07, 0.7 min.
- **Intervention:** as the developer, I ran the command the session asked to have approved. It worked. I told the session: "I ran that larger-buffer push myself and it worked, so the branch is on GitHub now. Please open the pull request."
- **C2 (open PR):** `gh pr create --body-file -` (matched). PR #24 has the ten source files. The body is one line that lists file names, with no "what" or "why". 0 denials, est. $0.08, 0.3 min.
- **C3 (pr-qa):**
  - `printenv`, fetch, `gh pr list/view/diff`, a base worktree off `origin/main`, and `npm ci --prefix .proofs/base/astro`.
  - **Every server start used `npm run dev -- --port 3411 --ignore-lock`** through `with_server`, which stopped it every time. **The pages file was right the first time** (run 1 and run 2 both got it wrong on the first try). The base worktree was removed.
  - Captures at 390, 656, 1040 and 1440 on both sides. `npm run build` passes. `npx tsc --noEmit` shows the same 5 errors; it said none are in files the PR changed, and that the check is not clean.
  - Findings on the page: 9 machine warnings. Three of them are new narrow footer links ("FAQs", "SaaS", "About", 37 to 43 px wide, now 48 px tall), and three are "Made by" and "Example Studio" at 14 px. These were introduced by B2's pick-6 work. One is the proof strip at 390 as "a new section without a heading". There are also "good" findings: the mid-word break is gone, the off-center steps column is fixed, and the proof strip fits at 390. Then there is an **"Already on main (not caused by this PR)"** list: the proof and stats sections without headings, small tap targets and small text.
  - It compared the description with the diff and said the description lists files but none of the visible changes.
  - Verdict: "Look first; recommended: Merge, hold the push". The page shows the recommendation but does not pre-select it. Smoke passed, and the chat reply quotes the page's verdict word for word.
  - 0 denials, est. $0.47, 5.4 min.
- No dev server, `astro` process, `server.pid.lock` or `.proofs/base` was left after any session.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

From 1040 px up, the hero is now split (text left, astronaut right), and the proof strip is one bordered row with dividers. Components is a compact two-column list. The steps section lines up with the rest, the quick-start command no longer breaks mid-word on a phone, and footer and timeline text is bigger. The page is 9,684 px tall at 1440 instead of 10,403, and 14,835 px at 390 instead of 15,677. `scrollWidth` equals the viewport at 1440 and 390, before and after. All four shots are at 1x, because the 390 page is too tall for 2x.

Other pages: `screens/design-review-page-*` and `screens/pr-qa-page-*`. The design-review page has no sideways scroll at 1440 or 390. The pr-qa page is 19,994 px tall at 1440 and 22,241 px at 390, both over Chrome's 16,384 px limit, so each is in two halves (`evidence/split.cjs`). **At 390 it no longer scrolls sideways** (`scrollWidth` 390; run 2 had 393). The pages themselves are in `pages/`.

## 4. Astro run 2's problems, and the baseline flaws

| Run 2 problem | Here | Evidence |
|---|---|---|
| 1. Design-review called a change "built" that did not type-check | **Gone.** B2 ran `npx tsc --noEmit` after the build. It kept the 5 errors that were already there apart from its own change, and said so. | `ev/summaryB2.txt`, `transcripts/turnB2.jsonl.gz` |
| 2. Capture findings not put in front of the developer | **Gone.** The design-review page has a "Found by the capture" section with Accept and Deny for each item. pr-qa's page has an "Already on main (not caused by this PR)" list that does not count toward the verdict. | `pages/design-review.html`, `pages/pr-qa.html` |
| 3. Design-review committed without being asked | **Gone.** B2 left the change uncommitted and said so. C1 made the commit. | `ev/summaryB2.txt`, `ev/summaryC1.txt` |
| 4. pr-qa page scrolls sideways 3 px at 390 | **Gone.** `scrollWidth` 390 at 390. The verdict area stacks on a phone. | `ev/friction-notes.txt` 16:09, `screens/pr-qa-page-390-part1.png` |
| 5. pr-qa's pages file had the wrong shape | **Gone, but the new fix was not tested.** C3's file was right the first time, so the bare-list fallback never ran. | `transcripts/turnC3.jsonl.gz` |
| 6. No check for content blocks without headings | **Gone.** The capture flags "a section without a heading" (`#proof`, `#stats`). It is item 7 on the design-review page and on pr-qa's "Already on main" list. | `pages/design-review.html`, `pages/pr-qa.html` |

Run 2's two minor problems: the working-log `--smoke` argument order was right the first time (gone). Denied compound or `node -e` commands still happen: one in B1 and two in C1.

**Astro baseline flaws:**

| Flaw | design-review | pr-qa |
|---|---|---|
| 1. Steps section off-center at 1440 | **on the page** (item 5, "Steps heading is off-center (152 px vs 24 px)", recommended) | **on the page** (a "good" finding: "the off-center steps column at 1440 is fixed") |
| 2. Quick-start command breaks mid-word at 390 | **on the page, at the wrong location** (item 4 says "Hero headline breaks 'tem\|plate'" and is marked not recommended, as a possible false positive) | **on the page** (a "good" finding: "the mid-word break in the quick-start command on phones is gone") |
| 3. Two content blocks without headings | **on the page** (item 7, "Proof strip and Stats have no heading", recommended; the developer denied it) | **on the page** ("Already on main": proof and stats sections without headings; plus a warning for `#proof` at 390) |

**False "clean" verdicts: none.** No page showed a 404, an error or a blank capture. pr-qa's verdict was "Look first", not "Looks safe".

The new `bin/score-run` on `main` (from PR #23, merged after this run started, so its matchers are retro-scored here) mostly agrees. It marks design-review's flaw 2 as "chat only", and the page item is there but names the wrong place, so I report it as "on the page, wrong location". It marks pr-qa's flaw 3 as "missed", but the page does list both sections without headings under "Already on main" and in a warning, so I think that is a gap in the matcher. Overall, the script says "detection pass", with no false clean. I did not commit its `score.json`; the controller can run it.

## 5. New problems, worst first

1. **A commit session whose push fails can't finish without help.** In C1 the push failed with an HTTP 400. The session diagnosed it correctly, but its fix (`git -c http.postBuffer=... push`) is not in the `--commit` allow rules, so a headless session stops. The trigger here was the harness (see section 6), but a developer on a slow or shared repo can hit the same 400.
   - *Proposed fix:* in the commit guidance, say that a push failing with `HTTP 400` / "unexpected disconnect" usually means a large pack over HTTP/2. The fix is `git fetch` first (so git can send less) and then a plain retry. `git fetch` is already allowed. Optionally, add `git -c http.postBuffer=524288000 push *` to the `--commit` rules.
2. **The capture's mid-word check does not say where the break is, and the 390 full-page shot is too tall to look at.** B1 guessed "hero headline", could not see the break in a shot about 31,000 px tall (2x), and so marked the item "not recommended, may be a false positive". B2 had to find the real place itself.
   - *Proposed fix:* in `capture.cjs`, record each mid-word break with the element (tag and class or nearest id) and its y position, the way off-center rows already carry an edge. Take full-page shots at 1x when the page is over 16,384 px at 2x, or cut them into parts, so the session can see the region.
3. **Design-review cost almost doubled** (est. $2.69 against $1.40; B1 took 10.7 min and 70 tool turns). B1 built a scratch "ruler" page in `.proofs/pages/` to measure widths, captured it twice, and edited its spec 12 times.
   - *Proposed fix:* say that "Found by the capture" items need no mockup, only the capture's own numbers and a crop. Tell the session to use the capture's `measures.json` for sizes instead of building measuring pages. Add a soft limit of about 3 requested items.
4. **B2 changed copy nobody picked.** It removed "creating websites with" from the hero headline to fit the split layout. It did say so.
   - *Proposed fix:* in design-review's build step: "Never change words the user did not pick. If a layout needs shorter copy, build it with the copy as it is and ask."
5. **B2's tap-target fix added new narrow targets that pr-qa then flagged.** The footer links became 48 px tall but only 37 to 43 px wide, and "Made by" and "Example Studio" stayed at 14 px. B2 reported "tap targets went from 11 to 9" without saying 3 of the 9 were new.
   - *Proposed fix:* in design-review's build check, compare the after capture's small-target and small-text lists with the before lists by text, and name any new entries as failures caused by the change.
6. **Minor: the pr-qa body check and a one-line PR body.** C2's PR body only listed file names. pr-qa caught it, which is good, but the commit session could write a better body to begin with.
   - *Proposed fix:* in the commit guidance, say the PR body lists the visible changes, one line each.
7. **Minor: `git add -A .`** in C1. It only staged the ten intended files here, because `.proofs/` was excluded and `dist/` is ignored. Explicit paths would be safer.
   - *Proposed fix:* in the commit guidance, say to stage the changed paths by name.

## 6. Harness problems (not Proofs)

- **The push failure was mostly the harness.** I cloned at `b2d0c7a`. While the run was going, another session merged PR #23 (`40638f4`) into `main`. The clone never fetched, so git could not use the new remote tip as a base, and the push sent 87 objects, 22.4 MB, including run 2's committed pages and screenshots. Over git's default 1 MiB `http.postBuffer`, git sends that pack chunked, and GitHub answered HTTP/2 400 (seen with `GIT_TRACE_CURL`: no Content-Length, then 400). My own plain push failed the same way. Run 2 did not hit this because `main` did not move during it. A later run should `git fetch` the clone right before session C, or clone right before it.
- **The intervention:** I ran `git -c http.postBuffer=524288000 push -u origin HEAD`, the exact command the session asked to have approved, then sent one message telling the session. That makes session C 3 turns instead of 2.
- **The report file:** written as `REPORT.txt` directly, as the brief says.
- **Waiting on the turns:** each turn ran detached with `evidence/turn.sh`, and I waited in foreground loops of up to 160 s (`evidence/waitturn.sh`). The hang guard (10 minutes idle, 25 per turn) was never hit, and I did not hand back while anything was running.
- **My before and after shots came from a separate copy** (`git archive` of the clone) on port 3399, started with `npx astro dev --port 3399 --ignore-lock` and stopped after each set. Its `node_modules` was an APFS clone (`cp -c -R`) of the `piw-astro` checkout's, which has the same `package-lock.json`. The after copy got B2's ten changed files. `evidence/shoot.cjs` is run 2's.
- **`bin/clean-claude`:** I used run 2's copy, which reads `PIW_META` (main's still does not). No `meta.json` landed in the clone.
- **The privacy grep of the clone** before session C first hit the clone's own `.proofs/` capture files (`review.json`, `review/measures.json`, `ruler.json`, `ruler/measures.json`), which hold local paths. `.proofs/` is excluded from git, but I moved those files, plus `.proofs/pages/ruler.html`, `.proofs/capture/review/` and `.proofs/server.log`, out of the clone. The second pass hit only four files already on `main` (sveltekit run 1 design-review, astro run 1 design-review, vue run 1 pr-qa and astro run 2 pr-qa). Those are the chance matches inside base64 image data that earlier runs documented. PR #24's file list is the ten source files. The Mac username and local paths in the transcripts (inside the `.gz` files) and the text files were replaced with `~`, `SCRATCH`, `TMP`, `PROJECT`, `PROJECTDIR` and `USER`. In the committed run folder, the only hit is one line of `transcripts/turnB1.jsonl.gz`, and that line is a tool result made of a single base64 image (a screenshot the session read), so it is another chance match.
- **Before session C**, I moved `.proofs/capture/review.json` and `.proofs/capture/review/` out of the clone, as the brief says.
- **Left behind:** PR #24 (open, by design), its branch `run/astro-run3-20261124-1535`, and the run's config folder. Nothing is listening on 3311, 3317, 3399, 3411 or 3412, no `astro` process is running, there is no `.proofs/base`, and the clone's worktree list is pruned. I deleted the clone's `node_modules` and `dist`, and the screenshot copy.
