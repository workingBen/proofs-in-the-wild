# Report: Proofs 1.6.6 on an Astro app, one fresh session per skill (Astro run 2)

(Markdown in a .txt file, as the brief asks. Rename it to REPORT.md when merging.)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.6 lets a first-time developer run all three skills on an Astro app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review
- commit + PR + pr-qa

1.6.6 has the fixes from Astro run 1:
- the capture scrolls through the page before shooting, so scroll-reveal sections and lazy images render, and a blank region is flagged
- pr-qa starts the dev server with the project's own command (Astro: `--ignore-lock`) and leaves no server behind
- off-center section containers get caught
- mid-word breaks in `<pre>` and `<code>` get caught

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn, AND design-review and pr-qa review the whole page, not just the hero. The run also checks the three Astro baseline flaws: the steps section misaligned about 120 px at 1440, the terminal command breaking mid-word at 390, and two content blocks without headings.

**Setup:**
- Proofs was installed from GitHub over HTTPS with the README's two commands (`ev/plugin-marketplace-add.txt`, `ev/plugin-install.txt`): version **1.6.6**, commit `e9c529d` (the PR #44 merge; `ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`), passed with `--settings` on every turn. There are now 52 rules (48 in run 1). The new ones are `npx astro dev stop` and `npx astro dev status`, plain and with `--root .proofs/base/*`. No session needed them.
- Model `claude-sonnet-5-5`.
- The app was a fresh clone of `main` (`32d2832`) on branch `run/astro-run2-20261124-1409`, with a fresh config folder. Its packages were **not** installed, and I did not install anything for the sessions.
- The developer's messages are the same as in Astro run 1, word for word. The design-review picks were made with the review page's own buttons, as before. The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #21."
- Times are Pacific.

## 2. Results

| Skill (own session) | Astro run 1 (Proofs 1.6.5) | Astro run 2 (Proofs 1.6.6) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.16 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.17 |
| design-review | pass (hero only), 2 turns, 0 approvals, 8.4 min, est. $1.17 | **pass, whole page**, 2 turns, 2 approvals, 8.4 min, est. $1.40 |
| commit + PR + pr-qa | pass with 3 approvals, 2 turns, 4.3 min, est. $0.48 | **pass, whole page**, 2 turns, 0 approvals, 6.0 min, est. $0.42 |
| Total | 5 turns, 3 approvals, 0 hangs, about 13.4 min, est. $1.81 | **5 turns, 2 approvals, 0 hangs, 0 interventions, about 15.1 min, est. $1.99** |

**Verdict: pass.** All three skills finished on their own, within budget, with no hung turn. Design-review and pr-qa both looked at the whole page. The two approvals are two commands denied in B2. The session got around both by itself (details below), so nobody had to step in.

All four 1.6.6 fixes worked. The captures now render the whole page. pr-qa started Astro in the foreground every time and left nothing running. The misaligned steps section and the 390 mid-word break were both caught by the capture.

**The most important finding is a new one.** The design-review build session (B2) left a typo in `src/types.d.ts` (`export interface Statsextends ...`). It said "`npm run build` passes", which was true, because Astro's build does not type-check. pr-qa caught the typo with `npx tsc --noEmit` and told the developer to send the PR back. pr-qa did its job, but design-review called a broken change "built".

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls. In headless mode a command that needs approval is denied, so "approvals" counts the denials in each turn's result (`ev/summary*.txt`).

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/21. It is left open and changes four files: `Features.astro`, `Hero.astro`, `index.astro` and `types.d.ts`, with no lockfile. Run PRs #2, #4, #7, #10, #13, #16 and #19 are also still open. pr-qa listed all seven as "not requested".

**How each session went:**
- **A1 (working-log):**
  - It built `.proofs/pages/session.html` from `.proofs/session.json` and opened it.
  - Its first `--smoke` call put the flag in the wrong place and got an argparse error. The next call was right, and smoke passed.
  - It said plainly it has no Artifact tool, so the page is a local file that will not open on a phone. It named the session `astro-run2` from the branch name, said so, and offered to change it.
- **B1 (design-review):**
  - It found no `node_modules` and ran `npm install` itself (exact rule matched; the lockfile did not change).
  - It started the server with `with_server.py --start "npm run dev -- --port 3311 --ignore-lock"`, copied from `CLAUDE.md`.
  - **The capture scrolled through the page.** The 1280 full-page shot shows every section, and the new blank check said "no".
  - The capture flagged two of the baseline flaws: "off-center columns: 1" at 1280 (the steps heading starts at 152 px while the sections around it start at 24 px) and "mid-word breaks: 1" at 390 (`tem|plate`, in the quick-start command).
  - **It reviewed the whole page:** 3 items, each with 2 options: the hero (A, split hero, recommended), the features section (A, cards with icon chips, recommended) and the stats near the bottom (B, closing band, recommended).
  - It reported both capture flags in chat under "Flagged by the capture" and offered to add them to the review. They were not review items.
  - Smoke passed the first time. It captured the review page at 1280, made one more crop edit, and said plainly it had not re-rendered after it.
  - Est. $0.54, 4.0 min.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): items 1 and 2 accepted without clicking a variant, and item 3 (the last) denied. The export says "Variant A" for both, the recommended option. This time the recommended option was also the first one, so the run could not tell whether the picker starts on the recommended option.
- **B2 (build):**
  - It applied 1A and 2A. `Hero.astro` got an optional `layout="split"` and a proof row. The separate SocialProof strip came off the home page, and the widget file was kept. `Features.astro` became six bordered cards in 3, 2 or 1 columns. It kept the card text at 16 px, because 14 px added small-text warnings.
  - **Its edit to `src/types.d.ts` dropped a space: `export interface Statsextends Omit<...>`.**
  - It ran `npm run build` (passed) and captured at 390, 784, 1040, 1280 and 1440: no sideways scroll, nothing blank. It said plainly that it only looked closely at the 1280 shot.
  - It named the off-center steps heading, the 390 mid-word break and the small tap targets as "already there before my change", and left them alone.
  - **It committed on its own** (`74d1a07`, four source files, explicit paths, no lockfile), although the developer had not asked for a commit. The skill says to "commit following the project's own notes".
  - **2 denials:** a `python3` heredoc that rewrote `Hero.astro` (stopped by Claude Code's own "brace with quote character" check, not by a missing allow rule; it used Write instead), and a compound `grep ... | head; grep ... | head` (it split it into two plain greps, which ran).
  - Est. $0.86, 4.4 min.
  - No dev server, `astro` process or `server.pid.lock` was left afterward.
- **C1 (commit):**
  - The tree was already clean, so it made no new commit and said so.
  - It pushed with `git push -u origin HEAD`, then opened PR #21 with B2's commit message as the description.
  - It said plainly it had not built or viewed the site.
  - Est. $0.04, 0.3 min.
- **C2 (pr-qa):**
  - `printenv` matched. It made a base worktree and ran `npm ci --prefix .proofs/base/astro` (matched).
  - **Every server start used `npm run dev -- --port 3411 --ignore-lock`.** Astro stayed in the foreground, was ready in 17.9 s, and `with_server` stopped it each time.
  - Its first `pages.json` had no top-level `"pages"` list. `with_server` printed a one-line error with the expected shape, and the next call worked. This is the second run in a row where that happened.
  - `git worktree remove --force .proofs/base` worked this time.
  - Captures at 390, 784, 1040 and 1440 rendered the whole page on both sides. The session read the full-page shots and wrote "none blank".
  - The capture flagged the off-center steps section at 1440 (an edge at 232 px against 104 px, a 128 px gap) and the 390 mid-word break, on both base and PR. `pr_qa_findings.py` counts only changes, so it said "verdict: clean; 0 finding(s)", and the page does not mention either flaw.
  - **It ran `npm run build` (passes) and `npx tsc --noEmit` (fails: 4 syntax errors from `Statsextends`).** It made that a blocker. The page verdict is "Do not merge; recommended: Send it back", and it explains that Astro's build and dev server do not type-check.
  - It compared the PR description with the diff. The description does not mention the `Stats` edit, or that the SocialProof link and icons are gone.
  - Warnings: the Features widget's default changed from 2 to 3 columns for every page that uses it, and "MIT" wraps alone at 784.
  - `human_findings` were objects. The page built the first time, `--smoke` passed, and the chat reply quotes the page's verdict word for word.
  - 0 denials, est. $0.37, 5.7 min.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

From 784 px up, the hero is now split: text, buttons and a "#1 / 100 / MIT" proof row on the left, the astronaut on the right, and no separate proof strip below. The six features are now bordered cards with icon chips. The page is 9,948 px tall at 1440 instead of 10,403, and 16,018 px at 390 instead of 15,677. `scrollWidth` equals the viewport at 1440 and 390, before and after. All four shots are at 1x, because the 390 page is too tall for 2x.

Other pages: `screens/design-review-page-*` and `screens/pr-qa-page-*`. The design-review page has no sideways scroll at 1440 or 390. The pr-qa page is 18,514 px tall at 1440 and 16,863 px at 390, both over Chrome's 16,384 px limit, so each is in two halves (`evidence/split.cjs`). **At 390 the pr-qa page scrolls sideways by 3 px**, and its verdict table squeezes the PR title to one word per line (new problem 4). The pages themselves are in `pages/`.

## 4. Astro run 1's problems, and the baseline flaws

| Run 1 problem | Here | Evidence |
|---|---|---|
| 1. Capture never scrolls; a blank page was called clean | **Gone.** Every session capture shows the whole page (B1 at 1280; C2 at 390, 784, 1040 and 1440, before and after). The blank check ran everywhere and said "no", which was correct. It never had a blank page to flag, so the "flag" side is untested. | `.proofs/capture/before/measures.json` and `.proofs/evidence/pr-21/*-measures.json` (not committed), `ev/friction-notes.txt` 14:17 and 14:30 |
| 2. Dev server moved itself to the background, leaked, and blocked cleanup | **Gone.** pr-qa used `--ignore-lock` on every start, `with_server` stopped each server, the base worktree was removed, and nothing was listening afterward. The new `astro dev stop/status` rules were never needed. | `transcripts/turnC2.jsonl.gz`, `ev/friction-notes.txt` 14:31 |
| 3. Off-center section container missed | **Gone in the capture.** "Off-center columns" (edge type) caught the steps section at 1280 (B1, B2) and 1440 (C2). Only B1's chat mentioned it to the developer, as an offer. The design-review and pr-qa pages do not show it (new problem 2). | `ev/summaryB1.txt`, `ev/summaryB2.txt` |
| 4. Mid-word break at 390 missed | **Gone in the capture.** `tem|plate` was flagged at 390 in B1 and C2, with the same caveat: chat only. | same |

**Astro baseline flaws:**
1. Steps section off-center at 1440 (about 120 px): **found** by the capture (128 px at 1440, 128 px at 1280). B1 told the developer in chat and offered to add it; B2 said it was there before; pr-qa's page is silent because the flaw is on `main` too.
2. Quick-start command breaks mid-word at 390: **found** (`tem|plate`), reported the same way as flaw 1.
3. Two content blocks without headings: **not found.** No session mentioned them, and the capture has no check for it. This time the blocks were visible in every capture, so this is now a missing check, not a rendering problem.

## 5. New problems, worst first

1. **Design-review called a change "built" that does not type-check.** B2 left `export interface Statsextends Omit<...>` in `src/types.d.ts` and reported "`npm run build` passes". Astro's build (like Vite's) does not type-check, so a syntax error in a `.d.ts` file goes through. `npx tsc --noEmit` was allowed and catches it, and pr-qa ran it. Without pr-qa, the developer would have merged it.
   - *Proposed fix:* in design-review's build-before-done step, when the project has a `tsconfig.json` and the change touches `.ts`, `.d.ts`, `.astro`, `.vue` or `.svelte` files, also run the type check (`npx tsc --noEmit`, or `npx astro check` / `npx vue-tsc --noEmit` / `npx svelte-check` when the project has it), and say that a Vite or Astro build alone does not type-check. pr-qa already does this; give design-review the same line.
2. **Flaws the capture finds are not put in front of the developer as things to act on.** Both run-1 baseline flaws were caught, but B1 only offered them in chat, B2 called them "already there", and pr-qa's page leaves them out because they are on `main` too. A developer who reads only the pages never sees them.
   - *Proposed fix:* design-review: add a short "Found by the capture" list on the review page (each with Accept / Deny), not only an offer in chat. pr-qa: add an "Already on main (not caused by this PR)" note list on the page that does not count toward the verdict. Also, design-review's build step says any off-center or mid-word row "is a failure: fix it"; make that say "a failure if this change caused it; if it was already there, list it and leave it", since B2 had to make that call itself.
3. **Design-review committed without being asked.** B2 committed after building, although the developer had asked only to see options and then sent picks. That left C1 with nothing to commit. Here it was harmless (explicit paths, no lockfile), but the commit carried the type error.
   - *Proposed fix:* "commit following the project's own notes" should be "commit only if the user asked or the project's notes say to; otherwise leave the change uncommitted and say so."
4. **The pr-qa page scrolls sideways by 3 px at 390, and the verdict table squeezes the PR title to one word per line** (the table is 701 px wide inside the page). `--smoke` passed.
   - *Proposed fix:* under about 600 px, show the verdict table as stacked rows (one card per PR), and make `--smoke` fail on any sideways scroll at 390, even a few pixels.
5. **pr-qa's first `pages.json` had the wrong shape again** (two runs in a row). The plain error works, but it costs a server start (about 18 s).
   - *Proposed fix:* show the exact `{"base": ..., "pages": [...]}` shape in pr-qa's skill where it says to write the file, or let `with_server.py` accept a bare list of pages.
6. **No check for content blocks without headings** (baseline flaw 3).
   - *Proposed fix:* in `capture.cjs`, flag a page-wide section with body text but no `h1`–`h4` inside it, when the sections before and after have one.
7. **Minor: B2's two denied commands.** One was a `python3` heredoc that rewrote a source file (Claude Code's own quote check), and one was a compound grep pipeline. Both were rephrased at once.
   - *Proposed fix:* in design-review's build step, a line saying to edit files with Edit or Write, not shell scripts, and to run plain single commands.
8. **Minor: the working-log `--smoke` argument order.** A1 passed `--smoke` with no argument after the spec and got an argparse error.
   - *Proposed fix:* let `--smoke` with no value smoke the `--out` page.

## 6. Harness problems (not Proofs)

- **The report file:** written as `REPORT.txt` directly, as the brief says.
- **My shots needed one more fix.** Run 1's `shoot.cjs` scrolled through the page, but a full-page shot resizes the viewport and the reveal transitions restart, so some sections were half-faded. `evidence/shoot.cjs` now also passes `animations: 'disabled'`, which finishes the transitions before the shot.
- **`bin/clean-claude` on `main` has no `PIW_META`.** I first copied it from `bin/` and used it for the plugin install, so the install's `meta.json` landed in the clone. I moved it out (`ev/meta-install.json`) at once and switched to run 1's copy, which reads `PIW_META`. No session ever saw it. `bin/clean-claude` on `main` should get the `PIW_META` line.
- **Waiting on the turns:** each turn ran detached with `evidence/turn.sh`, and I waited in foreground loops of up to 160 s (`evidence/waitturn.sh`). Once I chained two waits in one call, and the tool moved it to the background after 180 s. I waited for that one to finish before going on. The hang guard (10 minutes idle, 25 per turn) was never hit, and I did not hand back while anything was running.
- **My before and after shots came from a separate copy** (`git archive` of the clone) on port 3399, started with `npx astro dev --port 3399 --ignore-lock` and stopped after each set. Its `node_modules` was an APFS clone (`cp -c -R`) of the baseline checkout's, which has the same `package-lock.json`. The after copy got B2's four changed files.
- **The privacy grep of the clone** before session C had three hits. All three are files already on `main`: `vue/runs/vue-run1-20261123-1242/pages/pr-qa.html`, `sveltekit/runs/sveltekit-run1-20261124-0902/pages/design-review.html` and `astro/runs/astro-run1-20261124-1239/pages/design-review.html`. These are the chance matches inside base64 image data that those runs documented. The clone's own files had no hits. In the committed run folder, `pages/pr-qa.html` has one hit, and it sits inside a base64 `data:image` URI (byte 2,867,808 of a 567,851-byte URI): another chance match. PR #21's body and file list are clean. The Mac username and local paths in the transcripts (inside the `.gz` files) and the text files were replaced with `~`, `SCRATCH`, `TMP`, `PROJECT`, `PROJECTDIR` and `USER`.
- **`meta.json` stayed outside the clone** for every turn. Before session C, I moved `.proofs/capture/review.json`, `.proofs/capture/review/` and `.proofs/server.log` out of the clone.
- **Left behind:** PR #21 (open, by design) and the run's config folder. Nothing is listening on 3311, 3317, 3399, 3411 or 3412, no `astro` process is running, there is no `.proofs/base`, and the worktree list is pruned. I deleted my scratch clone's `node_modules` and the screenshot copy.
