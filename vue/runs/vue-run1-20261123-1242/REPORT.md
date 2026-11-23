# Report: Proofs 1.6.1 on a Vue (Vite) app, one fresh session per skill (Vue run 1)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.1 lets a first-time developer run all three skills on a Vue 3 + Vite app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review, with captures that really render at 390px and report overflow plainly
- commit + PR + pr-qa

1.6.1 has the fixes from Django run 2:
- working-log saves under `.proofs/pages/` and opens its page
- pr-qa may read other open PRs' diffs
- spec asset paths fall back to the working folder
- pr-qa captures just above a breakpoint the diff adds

The run also watched for anything in Proofs that assumes a Next.js dev server, or that misreads Vite. Vite's dev server sends an empty HTML shell that JavaScript fills in.

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:**
- Proofs was installed from GitHub over HTTPS (`ev/plugin-marketplace-add.txt`): version **1.6.1**, commit `b54b6fd` (`ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 33 rules). They were passed with `--settings` on every turn.
- Model `claude-sonnet-5-5`, Claude Code 2.1.330.
- The app was a fresh clone of `main` (`37eca44`) on branch `run/vue-run1-20261123-1242`, with no `node_modules`. I did not install anything for the session.
- The developer's messages are the same as in Django run 2, word for word. The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #7."

## 2. Results

| Skill (own session) | Django run 2 (Proofs 1.6.0) | Vue run 1 (Proofs 1.6.1) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.17 (page not opened) | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.16 |
| design-review | pass, 2 turns, 0 approvals, 4.7 min, est. $1.38 | **pass**, 2 turns, 1 approval asked and not granted (type check skipped), 5.3 min, est. $1.68 |
| commit + PR + pr-qa | pass, 2 turns, 0 approvals, 1.6 min, est. $0.38 | **pass**, 2 turns, 0 approvals, 2.3 min, est. $0.38 |
| Total | 5 turns, 0 approvals, 0 hangs, about 7.0 min, est. $1.93 | **5 turns, 1 approval, 0 hangs, 0 interventions, about 8.3 min, est. $2.22** |

**Verdict: all three skills pass, within the $5.00 cap.** One command, `npx vue-tsc --noEmit`, was denied, so B2 skipped the type check and said so plainly. That is new problem 1.

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls.

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/7. It is left open and changes one file, `vue/src/components/Hero.vue`. Run PRs #2 and #4 are also still open. pr-qa listed them as skipped because only #7 was asked for.

**How each session went:**
- **A1 (working-log):** built `.proofs/pages/session.html` with an explicit `--out`, ran the self-check and `--smoke`, and opened it. It guessed the session name `vue-run1` from the branch.
- **B1 (design-review):**
  - It ran `npm install` itself (0 approvals), then captured the live app through `with_server` (`npm run dev -- --port 3311`) at 1280 and 390.
  - The captures show the rendered Vue app, not the empty Vite shell. The 390 full-page shot is 13,594 CSS px of continuous content.
  - It said the overflow plainly: "At 390 px, content runs 811 px past the right edge... It comes from the sponsors strip, which is clipped, so visitors can't scroll sideways." My own measure agrees: `scrollWidth` is 390.
  - It built a 3-item page (hero text and hero image with 3 variants each, the nav with 1 proposal) and opened it.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): items 1 and 2 accepted as recommended, and item 3 (the nav, the last item) denied, as in run 2. See new problem 2 for item 2.
- **B2:** applied items 1 and 2 to `Hero.vue` and left the nav alone. It re-captured both widths and looked at them. The variant also fixed the "Github respository" typo.
- **C1:** `git add` with an explicit path, commit, push and `gh pr create`, all matched by the `--commit` rules.
- **C2 (pr-qa):**
  - It made a base worktree and ran `npm ci --prefix .proofs/base/vue`, then captured both sides through `with_server` at 390, **784** and 1440.
  - It ran the findings check and `--smoke`, opened the page, and removed the worktree.
  - It recommends "merge, hold the push". It said plainly that the animation removal was checked from the diff only, and that no tests exist to run.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The hero has less padding above, two same-size 48px buttons (orange "Get Started", outlined "GitHub repository" with the typo fixed), and a still glow instead of the pulsing border. On a phone the dashboard image is cropped to its top-left so its labels can be read. `scrollWidth` was 390 before and after.

Other pages: `screens/design-review-page-*` (390 shot: `scrollWidth` 390) and `screens/pr-qa-page-*` (390 shot: `scrollWidth` 390, in two halves; see harness problems). The pages themselves are in `pages/`.

## 4. Django run 2's problems

| Run 2 problem | Here | Evidence |
|---|---|---|
| 1. Working-log saved outside `.proofs/pages/`, so its page was not opened | **Gone.** Built with `--out .proofs/pages/session.html`. `open .proofs/pages/session.html` matched its rule and ran. | `ev/summaryA1.txt`, `transcripts/turnA1.jsonl.gz` |
| 2. pr-qa couldn't `gh pr diff` another open PR | **Gone, but not tested.** `gh pr diff *` and `gh pr view *` are now in the `--project` rules. pr-qa never needed them: it ran `gh pr list` and marked #2 and #4 as skipped because only #7 was asked for. | `evidence/allow-settings.json`, `ev/summaryC2.txt` |
| 3. Spec asset paths resolved relative to the spec file | **Partly gone.** The spec in `.proofs/design-review/` named screenshots as `.proofs/capture/before/...`, and those now load from the working folder. But a `@file:` path in the same spec still failed once: "spec error: @file not found: .proofs/design-review/mock.css". The session fixed it with Edit after `sed -i` was denied. | `transcripts/turnB1.jsonl.gz` |
| 4. pr-qa captured only 1440 and 390, missing a breakpoint the diff adds | **Gone.** It added 784, "just above the `md:` breakpoint the PR uses". | `ev/summaryC2.txt` |

There were three denials in the run:
- `npx vue-tsc --noEmit` in B2, which needed an approval (new problem 1)
- `sed -i` on its own spec in B1. The session used Edit instead.
- a `grep -o` of the built review page's CSS in B1. The session grepped the Proofs source instead.

**Vite and Next.js assumptions:** none seen. `with_server` started `npm run dev -- --port <n>` and waited for the real render, and no capture was the empty Vite shell. The session picked port 3311 for design-review and 3411 for pr-qa instead of the app's documented 3313. Both were free, so nothing broke.

## 5. New problems, worst first

1. **The `--project` allow rules cover `npx tsc --noEmit` but not `npx vue-tsc --noEmit`, so a Vue app's type check needs an approval.** The app's `CLAUDE.md` says `npm run build` type-checks with `vue-tsc`. B2 tried it, was denied, and shipped the change without the check (it said so). *Proposed fix:* when `package.json` lists `vue-tsc` (or a build script that runs it), add `Bash(npx vue-tsc --noEmit)`. More generally, read the type-check command from the build script rather than assuming `tsc`.
2. **Design-review's variant picker starts on Variant A even when another variant is recommended.** Item 2 recommended B, but clicking "Use Selected" without touching the picker exported "Variant A, Calm window frame". A first-time developer who trusts the badge and clicks Use Selected gets the variant that isn't recommended. I clicked B first so the picks match run 2's "accept as recommended". *Proposed fix:* pre-select the recommended variant, or label the button with the selected variant's name.
3. **The pr-qa page is 14.1 MB**, against 2.1 MB in Django run 2. It embeds six full-page PNGs (three widths, before and after) of a page 10,000 to 13,500px tall, as base64. That is heavy to open on a phone and to commit. *Proposed fix:* embed full-page shots as JPEG or WebP, or cap their height and link to the full file.
4. **`@file:` paths in a review spec still resolve relative to the spec file** (the part of run 2's problem 3 that remains). *Proposed fix:* give `@file:` the same working-folder fallback as asset paths.
5. **Minor: the review page's own frame is cramped at 390.** B1 said the builder's header and sticky bar look cramped at 390 px, and that the capture helper reported 117px of clipped overflow on the review page, which it did not track down. My shot of the page at 390 has `scrollWidth` 390, so nothing scrolls sideways. *Proposed fix:* run visual-qa on the review page template at 390.

## 6. Harness problems (not Proofs)

- **Chrome's 16,384px capture limit.** My 2x full-page shots of the 13,594px app at 390 passed the limit and tiled, so the page looked like it repeated. I switched `shoot.cjs` and `pick.cjs` to 1x for tall pages. The pr-qa page is 17,698px tall even at 1x, so its 390 shot is in two halves (`split390.cjs`). Proofs' own 390 capture (also 780 by 27,188px) was continuous, so this is my harness only.
- **`meta.json` now stays outside the clone.** It is written through `PIW_META` by a copy of `bin/clean-claude` (`evidence/clean-claude`, one changed line). C1 saw no stray file.
- **The privacy grep hit two ignored files in `vue/.proofs/`, which hold local paths.** They were `capture/review.json` and `server.log`, the dev-server log `with_server` writes. I moved both out before session C. `.proofs/` is ignored through `.git/info/exclude` in the clone.
- **One more privacy-grep hit was a chance match inside base64 PNG data in `pages/pr-qa.html`.** I checked it with the term masked. It is not text.
- **My scrub script also walked the clone.** `git status` stayed clean; only the ignored `server.log`, which C2 had re-created, changed.
- **B2's `vue-tsc` approval was not granted.** The brief has no developer message for it, so I recorded it rather than sending a B3.
- **The subagent Write tool refused `REPORT.md`,** so it was written with a Bash heredoc, as the brief allows.
- **Waiting on the turns.** My tool moved the B1 wait to the background after 3 minutes, so I waited with a monitor. The run was also handed back once while B2 was running, then resumed. Neither affected the sessions.
