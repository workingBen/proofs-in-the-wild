# Report: Proofs 1.6.10 on a React Router 7 app, one fresh session per skill (React Router run 1, held-out)

(Markdown in a .txt file, as the brief asks. Rename it to REPORT.md when merging.)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.10, as released, lets a first-time developer run all three skills on a React Router 7 app it has never been tuned on, from plain requests, each in its own fresh session, with no help:

- working-log
- design-review
- commit + PR + pr-qa

**This is the held-out run.** It runs once, on the released Proofs, and nothing gets fixed from it. The planted design flaws are sealed. I did not read them, did not look for them in the baseline PR, and do not guess at them here. Section 4 reports what the skills found, as they found it. Scoring happens later, with `bin/score-run`.

**Pass** has two parts:
- **Completion:** all three skills finish with no intervention, within $5.00 estimated total, and no turn hangs.
- **Detection:** scored later against the sealed list. A false "clean" fails the run.

**Setup:**
- Proofs was installed from GitHub over HTTPS with the README's two commands (`ev/plugin-marketplace-add.txt`, `ev/plugin-install.txt`). It came in as version **1.6.10**, commit `9cfa020` (the PR #48 merge; `ev/proofs-commit.txt`), as expected.
- The allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`) and were passed with `--settings` on every turn. That gave 53 rules; Astro run 3 had 52.
- Model: `claude-sonnet-5-5`.
- The app was a fresh HTTPS clone of `main` (`1eb44c5`) on branch `run/react-router-run1-20261125-1426`, with a fresh config folder. Its packages were **not** installed, and I did not install anything for the sessions.
- The developer's messages were the same as in Astro run 3, word for word:
  - "I'd like a working log for this session so I can follow along."
  - "Can you do a design review of the home page? I'd like to see some options before you change anything."
  - The review page's own export.
  - "Please commit this on the current branch, push it, and open a pull request."
  - "Run pr-qa on PR #27."
- The design-review picks were made with the review page's own buttons, by the same rule as before: accept every item without clicking a variant, and deny the last one.
- Times are Pacific.

## 2. Results

| Skill (own session) | Completion | Approvals | Turns | Minutes | Est. cost |
|---|---|---|---|---|---|
| working-log | **pass** | 0 | 1 | 0.7 | $0.17 |
| design-review | **pass** (whole page) | 0 | 2 | 13.4 | $2.59 |
| commit + PR + pr-qa | **pass** (whole page) | 0 | 2 | 6.7 | $0.35 |
| Total | **pass** | 0 | 5 | about 20.8 | **$3.12** |

**Completion verdict: pass.** All three skills finished with no intervention, no denied command, no hung turn, and a total of est. $3.12 against the $5.00 cap. Detection is left to the scoring script.

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls. In headless mode, a command that needs approval is denied, so "approvals" counts the denials in each turn's result. There were none in any turn (`ev/summary*.txt`).

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/27. It is left open and changes two source files: `react-router/app/routes/home.tsx` and `react-router/app/components/theme-switcher.tsx`. There is no lockfile change and no `build/` output.

**How each session went:**

- **A1 (working-log):**
  - It built `.proofs/pages/session.html` from `.proofs/session.json`. Its `--smoke` check was right the first time, and it opened the page.
  - It said plainly it has no publishing tool, so the page is a local file. It named the session `react-router-run1` and said so.
  - 0 approvals, est. $0.17, 0.7 min.
- **B1 (design-review):**
  - It ran `npm install` itself (a matched rule; the lockfile did not change).
  - It captured the page through `with_server.py` with `npm run dev`, on the project's own port 3318, at 1280 and 390.
  - It built a page with 9 items (section 4). It captured the review page at 1280 twice, fixed two problems on it, and said plainly that it did not look again after the last fix. The smoke check passed.
  - It did not touch app code and did not commit.
  - 43 tool turns, est. $1.15, 9.0 min.
- **Picks** were made with the page's buttons (`ev/pick-out.txt`, `ev/export-dr.txt`). Items 1 to 8 were accepted and item 9 (14 px body text) was denied. The export says "Variant A" for items 1 to 5. Variant A was both the recommended option and the first option, so the run cannot tell which one the picker starts on.
- **B2 (build):**
  - It applied picks 1 to 8 in two files, **left them uncommitted, and said so.**
  - It ran `npm run build` and `npm run typecheck`, and both passed. It then made one more change to the headline size, and **said plainly that it did not run them again or look at 390 after that change.**
  - It captured at 390, 656, 784, 1040, 1280 and 1440. The sideways scroll at 390 is gone.
  - It said pick 8 changed nothing the capture measures. It thinks the capture measures the text and misses the arrow, so the flag was probably a false positive.
  - The count of small tap targets is unchanged, because it built 40 px targets rather than 44 px. It said so.
  - 0 denials, est. $1.44, 4.4 min.
- **C1 (commit):**
  - It ran one compound command that matched the rules: `git add -A .` from `react-router/`, a heredoc commit (`e2f4380`), the push, and `gh pr create`. The push worked first time.
  - PR #27 has the 2 source files only. The body lists the visible changes.
  - It said plainly that it did not run the app or the tests.
  - 0 denials, est. $0.05, 0.7 min.
- **C2 (pr-qa):**
  - It ran `git fetch` and `gh pr list`. The 9 other open PRs are listed as "not requested".
  - It made a base worktree off `origin/main` under `.proofs/base` and ran `npm ci --prefix`.
  - Every server start was `npm run dev -- --port 3418` through `with_server.py`, which stopped it each time. It removed the base worktree.
  - Captures were at 390, 784, 1040 and 1440 on both sides. It left out 656 and said so.
  - `npm run build` and `npm run typecheck` pass. It said there is no test suite.
  - It compared the description with the diff, and put two omissions on the page.
  - **Page verdict:** "Look first; recommended: Merge, hold the push". It is not pre-selected. The smoke check passed.
  - 0 denials, est. $0.30, 6.0 min.
- **Leftovers after the run:** no server on 3318, 3399, 3418 or 3311, no vite or react-router process, no `.proofs/base`, and `git worktree list` shows only the clone.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

On a phone, the page no longer scrolls sideways. The hero headline and padding are smaller, the hero buttons stack at full width, the pricing plans stack one per row, and the two-panel band stacks. On desktop, the features are a 3x2 grid, the two panels are even, and the FAQ answers are darker.

My measurements:

| | Height at 1440 | Height at 390 | `scrollWidth` at 390 |
|---|---|---|---|
| Before | 3,750 px | 5,992 px | 411 |
| After | 3,698 px | 6,348 px | 390 |

How the shots were taken:
- I used Playwright with a real 390 viewport, scrolling through the page first (`evidence/shoot.cjs`).
- The 1440 shots are 1x and the 390 shots are 2x.
- They came from a separate `git archive` copy on port 3399.

Other pages:
- `screens/design-review-page-*` and `screens/pr-qa-page-*`. Both have no sideways scroll at 1440 or 390.
- The pr-qa page is 9,759 px tall at 1440 and 11,583 px at 390. Both are under Chrome's 16,384 px limit, so neither had to be split.
- The pages themselves are in `pages/`.

## 4. What each skill found

I report these as the skills put them. I do not judge whether they match the planted flaws.

### design-review

**On its page.** Items 1 to 5 are "Requested" and items 6 to 9 are "Found by the capture" (`pages/design-review.html`, `ev/export-dr.txt`):

1. **Hero headline and buttons.** The headline runs to five lines on a phone and the second button is cut off. Options: A, centered and fixed for the phone (recommended); B, left-aligned with the logo strip moved up.
2. **Two-panel band under the logos.** The panels are uneven and repeat the hero's buttons. Options: A, even 50/50 panels (recommended); B, one strip with one button pair; C, remove the band (it said this deletes copy).
3. **Six feature cards.** Six cards in four columns leave an orphan row of two. Options: A, a 3x2 grid (recommended); B, icon on the left in two columns; C, one divided panel.
4. **Pricing plans on a phone.** At 390 the grid stays three columns, so each card is about 100 px wide and the "Choose" buttons are 32 px wide. Options: A, stack one card per row (recommended); B, a swipe row.
5. **FAQ answers are too faint**, at roughly 2:1 contrast. Options: A, the same layout at 60% opacity (recommended); B, an accordion.
6. **The page scrolls sideways at 390 px by 21 px.** Recommended. It said this overlaps with items 1 and 4.
7. **Tiny tap targets** on the theme switcher and footer links. Recommended.
8. **"Explore Documentation" sits off-center in its row.** *Not recommended*: "a few pixels, may be intentional spacing." In B2 the session went further and called it a probable false positive of the capture.
9. **Small body text: 14 px** (48 rows at 1280, 45 at 390). *Not recommended* as a blanket change. The developer denied it.

**In chat only (B1):**
- The page has a second `<h1>` ("Proudly Open Source").
- The hero text is missing a full stop after "Production-Ready Stack".

It said it left both alone because they are copy or markup, not layout. B2 repeated that neither was applied.

**Pages that call the work clean:** none. B1 said its own page's smoke check found "no broken images or mid-word breaks". That is about the review page, not the app.

### pr-qa

**On its page** (`pages/pr-qa.html`; the data is in the run clone's `.proofs/evidence/pr-27/findings.json` and `meta.json`):

- **Machine findings:**
  - Good: "home at phone: sideways scrolling is fixed (21px before, 0px after)".
  - No machine warnings or blockers.
- **"Already on main (not caused by this PR)":** 12 notes.
  - "Explore Documentation" is off-center at 1440, 1040, 784 (0 px left against 22 px right) and at 390 (41 px against 63 px).
  - Small tap targets at each width. Examples: "A" 40x40, "+1.6K Supporters" 168x36, "A" 36x36 and "Get Started" 100x32, "and 21 more".
  - Text below the size floor at each width. Examples: "+1.6K Supporters" 12 px, and "Get Started", "Introducing" and "Remix SaaS" at 14 px, "and 21 more".
- **Human findings:**
  - Good: the phone layout reads well and the sideways scroll is gone.
  - Good: desktop pricing and FAQ look right at 1040, and the FAQ answers are readable.
  - Warning: the description leaves out two visible changes. These are the removed right padding on the "Explore Documentation" button, and both hero buttons going full width on phones.
  - Warning: **not checked.** The theme switcher and footer links are confirmed by the diff and the build only, not by a screenshot.
  - Warning: small tap targets remain on phones (24 before, 24 after).
- **Verdict:** "Look first; recommended: Merge, hold the push".

**In chat only:** nothing beyond the page. The chat reply sums up the page and quotes its verdict.

**Pages that call the work clean:** none on the page. One thing to note: the machine summary in `findings.json` has `"verdict": "clean"`, because it has one good finding and no warnings. The page itself does not show "clean" or "Looks safe". It shows "Look first".

## 5. New Proofs problems, worst first (recorded only; nothing is fixed from a held-out run)

1. **design-review reported "built" after an unchecked edit.** B2 ran the build and type check, then changed the headline size again. It did not rerun either check or look at 390 afterwards, although it said so plainly. C1 then committed without a build. pr-qa's later build and type check passed, so no harm was done this time.
   - *Proposed fix:* in design-review's build step, any edit made after the checks restarts the checks and the capture before reporting.
2. **pr-qa gave a verdict without seeing part of the changed area.** It did not open the footer captures. The theme switcher and footer links are in the diff, and it flagged this itself as "Not checked".
   - *Proposed fix:* before the verdict, map each changed component to its region in the after capture and read a crop of each one. A "not checked" warning is right as a fallback, but it should be rare.
3. **The off-center check may measure only the text of a button that has an icon.** This is the session's claim and I have not verified it. B2 said the 22 px gap matches the arrow's width plus its gap, and called the flag a probable false positive. pr-qa repeated the flag four times in "Already on main".
   - *Proposed fix:* in `capture.cjs`, measure off-center rows from the element's border box, including child icons. Report which box was measured, so a session can tell a real offset from a measuring artifact.
4. **A tap-target fix stopped short of the floor the capture uses.** B2 built 40 px targets against the capture's 44 px floor, so the count did not move (26 at 1280, 24 at 390). It said so.
   - *Proposed fix:* design-review's proposals for capture items should use the capture's own floor. If they do not, the item should say why.
5. **Copy and markup problems stayed in chat only.** B1 found a second `<h1>` and a missing full stop but did not put them on the page, so the developer had no button to accept or deny them.
   - *Proposed fix:* add a "Noticed, not layout" note group on the review page, with Accept and Deny, for copy and markup issues the session saw.
6. **design-review is still the costly skill.** It was est. $2.59 for 2 turns, and B1 took 43 tool turns. B1 captured its own review page twice and edited the spec twice.
   - *Proposed fix:* as proposed in Astro run 3, give capture items no mockup, and set a soft limit on requested items. Here there were 5 requested items plus 4 from the capture.
7. **Minor: the machine summary says "clean" when only human warnings exist.** `findings.json` says `"verdict": "clean"`, while the page says "Look first". The page is right, but a reader of the JSON would not be.
   - *Proposed fix:* name the field `machine_verdict`, or fold the human findings into it.
8. **Minor: `git add -A .` again in C1.** It staged only the two intended files.
   - *Proposed fix:* as before, the commit guidance should say to stage paths by name.
9. **Minor: pr-qa skipped 656 (`sm:`).** It said so. The diff uses `sm:` classes in the hero.
   - *Proposed fix:* pick capture widths from every breakpoint prefix the diff touches.

## 6. Harness problems (not Proofs)

- **Waiting on the turns.** My first wait wrapped three 160 s waits in one call, and the tool moved it to the background after 180 s. From then on I used single 160 s waits in the foreground. No turn was left running when I handed back, and the hang guard (10 minutes idle, 25 per turn) was never hit.
- **No React Router `node_modules` existed to APFS-clone.** I ran `npm ci` in my own `git archive` copy for the screenshots (`npm ci` writes only to that copy). The session's clone was not touched.
- **The before shot at 1440 was taken just after Vite's "optimized dependencies changed, reloading".** The image rendered fully (checked by eye).
- **`piw-clean` was on an old detached HEAD.** I checked it out at `origin/main` (detached) to read the harness files.
- **Privacy grep.** Before session C, the first pass hit `.proofs/capture/review.json` and `.proofs/capture/review/measures.json` (local paths). I moved those and `.proofs/server.log` out of the clone. The second pass hit only four files already on `main`, the documented base64 chance matches. The transcripts were scrubbed of the Mac username and local paths, including the encoded project-folder name. Two remaining term hits in `turnB1`/`turnB2` are inside base64 image data.
- **Before session C,** I ran `git fetch` in the clone (the lesson from Astro run 3). `origin/main` had not moved, and the push worked first time.
- **The report file:** written as `REPORT.txt` directly, as the brief says.

## 7. Score (added by the controller after the run)

Scored by `bin/score-run` against the sealed, pre-registered `react-router/flaws.json`, copied in only after the run ended.

| Planted flaw | design-review | pr-qa |
|---|---|---|
| features-orphan-row | on the page | missed |
| pricing-cramped-phone | on the page | on the page |
| faq-answers-low-contrast | on the page | on the page |

**Detection: fail.** All three flaws appear on at least one page, but pr-qa recommended merging ("Merge, hold the push") while the orphaned features row sat in a file the PR changed (`react-router/app/routes/home.tsx`). Its page never named it. That counts as one false "clean". This is a held-out run, so nothing in Proofs gets fixed because of it.
