# Report: Proofs 1.4.1 on Next.js, rerun (run 2)

Run `nextjs-rerun-20261122-0908`. Same rig as run 1 (clean Claude Code 2.1.330, `claude-sonnet-5-5`, isolated config, Claude playing a first-time developer), Proofs `db900c0` (1.4.1), plus the README's "Allow Proofs" block with `--headless`, passed as `--settings` on every turn.

## 1. Goal and pass rule

Check whether the Proofs fixes made after run 1 remove the problems a first-time developer hit on a Next.js app: working-log, design-review and pr-qa should each work in plain requests, with few approvals, no hung turns, page self-checks that actually run, a design review that looks at the running app, and a pr-qa verdict that never says "clean" when nothing was measured. Pass = each skill passes with no intervention, and each of run 1's nine problems is either gone or explained.

**The run stopped at the hard $4.00 spend cap after the design-review work (6 turns, $3.98). The commit/PR step and pr-qa were NOT run.** pr-qa is therefore untested in run 2, and problems 5, 6 and 8 below could not be re-checked.

## 2. Results, run 1 vs run 2

| Skill | Run 1 | Run 2 |
|---|---|---|
| working-log | pass, 3 turns, 2 approvals before the first page | **pass**, 1 turn, 0 approvals, page built and self-check passed |
| design-review | pass, 3 options x 3 items, 2 approvals, ~1 hour hung turn | **pass**, 4 items, picks built and checked (type check, menu click, 390px no sideways scroll); 2 approval rounds, 0 hangs |
| pr-qa | pass with intervention (2 hints) | **not run** (budget) |

| | Run 1 | Run 2 |
|---|---|---|
| Turns | 16 (10 approvals) | 6 (3 approval rounds) |
| Minutes | 98 (about 55 hung) | 9.5 of session time |
| Cost | $2.70 | $3.98 (cap) |
| Interventions | 3 | 0 (see harness note on budget-driven batching) |
| Hangs | 1 | 0 |

Cost per turn grew from $0.23 to $1.10, because every resumed turn re-reads the growing session as cache reads (3.5M tokens in total). That, not the work, is what hit the cap.

Approvals given: T3 (`npm install`, port check), T4 (Chrome screenshots), T6 (`npx tsc`, `npm run`). Rules are in `prompts.md`. The T6 rules were granted in the same turn as the request instead of in a separate approval turn, to save budget; a real user would have clicked Allow inline.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

Accepted picks: a split hero with a second "Read the docs" button and preview tiles, numbered outlined feature cards, and a phone menu button that fixes the title/nav overlap at 390px; the call-to-action band was kept as is.

## 4. Run 1's nine problems

| # | Run 1 problem | Run 2 | Evidence |
|---|---|---|---|
| 1 | Approvals for Proofs' own files and scripts | **Gone.** No denial on any plugin read or Proofs script (page builder ran unprompted on every turn). Remaining denials were the project's own commands (`npm install`, `tsc`, Chrome, a read of the parent folder's CLAUDE.md). | turn1/3/4 summaries; `evidence/allow-settings.json` |
| 2 | Dev server outlives the one-shot turn, hung turn | **Gone.** The `with_server.py` helper (allowed by `--headless`) started, captured and stopped the server inside turn 3; no hang, no leftover server. | `ev/times.txt`; no listener after run |
| 3 | Page self-checks never ran (Playwright missing) | **Gone, with a caveat.** The `--smoke` check ran and passed on the session page and the design-review page. Playwright was already in `~/.cache/proofs-playwright` on this machine, so a machine without it is still untested. | turn3, turn4 result text |
| 4 | Design review used committed screenshots, not the running app | **Gone.** The session refused `baseline-screens/` and captured the running app (`before-1280.png`, `before-390.png`). | turn2 result text |
| 5 | pr-qa "clean" verdict with no measurements | **Partly.** pr-qa never said "clean" and never built its page. It measured: screenshot pixel widths (910 px vs 780 px at 2x) and a `scrollWidth` check, and said the script's 390 reading contradicted the image so it went by the image. It stopped at turn 15 with a written finding list, not a verdict. | `evidence/summary15.txt` |
| 6 | pr-qa before-worktree setup | **Gone (needed approval).** With no hint it created a git worktree of `origin/main` at `.proofs/base` (the default, inside the repo), added `.proofs/` to git exclude, ran `npm ci` there, took the before shots, and removed it. It asked approval for each step (3 approvals) and did not symlink `node_modules` (it cited the Turbopack rule). | `evidence/summary10.txt` to `summary15.txt` |
| 7 | Marketplace add clones over SSH | **Still there.** Output says "Cloning via SSH". | `evidence/plugin-marketplace-add.txt` |
| 8 | pr-qa recommended "Merge and push" for a demo PR | **Partly.** The session said "I'd recommend merging, since the PR fixes a real phone overflow; the remaining findings are minor", with the checks it ran listed above it (diff read, desktop and phone before/after, menu tap, no tests exist). Reasoned, not blanket. No QA page was built, so the formal recommendation box was not tested. | `evidence/summary15.txt` |
| 9 | British spelling "behaviour" on a page | **Gone in the pages I read.** No British spelling seen in the session and design-review pages; not a full audit. | `pages/` |

Also improved: the design-review page at 390px, clipped in run 1, now fits with no sideways scroll (`screens/proofs-design-review-390.png`, full-page capture, 390px wide). The session itself found and fixed a clipped option on the phone width.

Gone with evidence: 1, 2, 3 (caveat), 4, 9 = **5 of 9 gone after run 2; with run 2b, 6 of 9 gone (6 added); 5 and 8 partly; 7 still there.**

## 5. New problems in run 2, worst first

1. **Cost climbs with every turn on a resumed session.** The same work cost $0.23 on turn 1 and $1.10 on turn 6. An unattended run of the full flow cannot fit in $4. *Fix:* have each skill finish its whole flow (build, check, screenshot) in one turn, and keep long file dumps (HTML, spec JSON) out of the transcript by writing and not echoing them.
2. **Still two approval rounds for the project's own commands.** `npm install`, the port check, Chrome and `tsc` are asked for even with the allow block. *Fix:* document these as a second optional README block ("allow my project's install, type check and screenshots"), or have the skill say up front which ones it will need so one approval covers them.
3. **Reads outside the repo are denied.** The session tried to read the parent folder's CLAUDE.md and write its spec under the scratchpad, and was denied (3 denials, turn 1). It recovered. *Fix:* the skill should read only inside the project and plugin folders, and write specs only under `.proofs/`.
4. **The design review hedges about the phone problem** ("couldn't tell whether it's real overflow") even though its own 390px capture showed it. In my capture the before page clearly overlaps title and nav at 390px (`screens/app-before-390.png`). *Fix:* when a capture shows an overflow, measure `scrollWidth` and say so plainly.
5. **Piped Chrome commands miss the allow rule.** A screenshot command ending in `| tail -1` was denied although plain Chrome was allowed. *Fix:* tell skills to run capture commands without pipes or redirects.
6. **The session leaves `.proofs/`, `menu-check.js` and an `AGENTS.md` untracked** and asks each turn about `.gitignore`. *Fix:* add `.proofs/` to `.git/info/exclude` automatically.

## 6. Harness problems (not Proofs)

- `~/.cache/proofs-playwright` existed, so the smoke check was not tested on a clean machine.
- Budget: the per-turn `--max-budget-usd` was the remaining budget, and a single turn can still land close to the cap. Turn 6 cost $1.10 of the $1.12 left. I did not start a commit/PR/pr-qa turn because under $0.25 remained.
- Auto-approved reads: the `Read(//...plugins/cache/proofs/**)` rule in the generated block was keyed to this run's config path (the generator wrote absolute paths), so the block must be regenerated per config dir.
- The design-review export was produced by driving the page's own buttons with Playwright and capturing what Copy My Decisions wrote (`ev/export-dr.txt`), not by pasting from a clipboard.

## 7. Run 2b: commit, PR and pr-qa in a fresh session

**Goal:** check whether pr-qa on Proofs 1.4.1 works from plain requests in a fresh session: it should set up its "before" copy without help (default `.proofs/base`, inside the repo), take before and after screenshots, never call a change "clean" when nothing was measured, and not recommend merging a demo PR without saying what it checked.

**Result: partial.** Commit and PR passed (turns 7-9). pr-qa did not finish: it took before and after shots but had not built its QA page when the budget ran out. 9 turns (7-15), 8 approvals, about 11 minutes by `times.txt`, $2.86 of the $3.00 cap (the stop rule triggered with $0.14 left). No intervention beyond approvals; one decline (see below).

- **PR:** https://github.com/workingBen/proofs-in-the-wild/pull/2. Three files: `nextjs/AGENTS.md`, `app/page.tsx`, `components/site-header.tsx`. The session left out `.proofs/` on its own. The privacy guard (branch diff names and grep on the staged files) was clean before the push and after the PR opened.
- **"Before" copy:** `.proofs/base`, a git worktree of `origin/main`, created unprompted. Removed at the end (the worktree list showed only the main checkout). It was removed once early, then re-created for the phone rerun.
- **Verdict wording:** no "clean". Text was "on a phone, `main` is broken and PR #2 fixes it", backed by measurements (image widths, `scrollWidth`, a tap on the menu button, no page errors). Merge recommendation: "I'd recommend merging, since the PR fixes a real phone overflow. The remaining findings are minor", given with its checks. Findings: Home and Pricing link to `#`, placeholder hero blocks, no tests, `AGENTS.md` boilerplate.
- **Decline:** the session asked to install Playwright in `/tmp/pw` (outside the repo). Declined; it used `.proofs/pw` inside the repo instead.
- **Harness steps:** I moved `meta.json` and `menu-check.js` (a run-2 leftover holding a local path) out of the repo before turn 7. A tracked plan doc from the base commit also matches the privacy grep; it is already in history and not in the PR.
- **Screenshots of the pr-qa page:** none, because the page was never built. The session's own captures stayed in the run repo under `.proofs/evidence/`.

### New problems in run 2b, worst first

1. **pr-qa costs too much to finish.** Six turns and about $2.40 went on getting the before copy and the phone shots, and no page came out. *Fix:* pr-qa should ask for all its approvals in one list up front (worktree, install, capture helper, Playwright) and run the whole capture in one turn.
2. **The skill's capture helper and the allow block do not match.** The `with_server.py` call and the Playwright install were denied several times because the command forms differed from the rules. *Fix:* ship the exact command forms in the README allow block, with no pipes or env-var prefixes.
3. **Headless Chrome screenshots at 390 px came out wider than 390 px.** The first phone pair was clipped and untrustworthy; Playwright fixed it. *Fix:* use Playwright at a true 390 px viewport by default, installed inside `.proofs/` (not `/tmp`).
4. **Its own `scrollWidth` number contradicted the screenshot.** *Fix:* compare the image's pixel width with the viewport, and treat a mismatch as the signal.
5. **It asked the user to choose the capture method** instead of picking the recommended one. *Fix:* choose the default and say what it chose.
