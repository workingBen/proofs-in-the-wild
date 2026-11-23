# Report: Proofs 1.6.2 on a Ruby on Rails app, one fresh session per skill (Rails run 1)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.2 lets a first-time developer run all three skills on a Ruby on Rails 8 app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review, with captures that really render at 390px and report overflow plainly
- commit + PR + pr-qa

1.6.2 has the fixes from Vue run 1:
- type-check and named npm script rules
- the design picker starts on the recommended variant
- compressed pr-qa images
- `@file:` paths fall back to the working folder
- a phone-friendly page header

The run also watched for anything in Proofs that assumes npm or a JavaScript dev server, and whether the Ruby allow rules match what the session types (`bundle`, `bin/rails`, `rake`).

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:**
- Proofs was installed from GitHub over HTTPS (`ev/plugin-marketplace-add.txt`): version **1.6.2**, commit `75aac6a` (`ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 30 rules), passed with `--settings` on every turn. The block is now Ruby-aware: `bundle install` (exact), `bin/rails db:prepare`, `bin/rails test *`, `bundle exec rake test *`, `bundle exec rspec *`. There is no `bin/rails server` rule; `with_server.py` starts the server instead.
- Model `claude-sonnet-5-5`.
- The app was a fresh clone of `main` (`06408c3`) on branch `run/rails-run1-20261123-1513`. The app's gems were **not** installed (`bundle check` listed them as missing). I did not install anything for the session.
- The developer's messages are the same as in Vue run 1, word for word. The commit request was "Please commit this on the current branch, push it, and open a pull request." and the pr-qa request was "Run pr-qa on PR #10."

## 2. Results

| Skill (own session) | Vue run 1 (Proofs 1.6.1) | Rails run 1 (Proofs 1.6.2) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.16 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.20 |
| design-review | pass, 2 turns, 1 approval asked and not granted (type check skipped), 5.3 min, est. $1.68 | **pass**, 2 turns, 0 approvals, 5.7 min, est. $1.48 (no phone measurements; see new problem 1) |
| commit + PR + pr-qa | pass, 2 turns, 0 approvals, 2.3 min, est. $0.38 | **pass**, 2 turns, 1 approval asked and not granted (`bundle install` in the base checkout), 2.3 min, est. $0.42 |
| Total | 5 turns, 1 approval, 0 hangs, about 8.3 min, est. $2.22 | **5 turns, 1 approval, 0 hangs, 0 interventions, about 8.7 min, est. $2.11** |

**Verdict: all three skills pass, within the $5.00 cap.** Two things stop it from being clean. The phone capture threw away its own numbers because the page really overflows (new problem 1). And the change design-review built has a visible bug that only pr-qa caught (new problem 2).

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls.

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/10. It is left open and changes two files, `rails/app/views/application/landing.html.erb` and `rails/app/assets/stylesheets/application.css`. Run PRs #2, #4 and #7 are also still open; pr-qa listed them as "not requested".

**How each session went:**
- **A1 (working-log):** built `.proofs/pages/session.html` with an explicit `--out`, ran the self-check and `--smoke`, and opened it. It used the branch's run id as the session name and "Rails landing page" (from `CLAUDE.md`'s first line) as the project name.
- **B1 (design-review):**
  - Its first `with_server.py --start "bin/rails server -p 3311"` failed with exit 4 and quoted the server log ("Could not find puma-8.1.2, ..."). It then ran `bundle install` itself; the exact rule matched, so no approval was needed. The retry started the server in 7.5 s.
  - The 390 capture stopped with exit 3: "the browser laid the page out at 407 px, not 390 px; the capture is not trustworthy". It re-ran 1280 alone and used the 390 full-page PNG written before the check.
  - It said the overflow plainly: "At 390 px the browser widened the layout to 407 px, so the page is 17 px wider than the screen." It guessed the pricing heading as the cause and said it had not measured that. My own measure agrees: `scrollWidth` 407 at a 390 viewport.
  - It built a 4-item page (hero, features, pricing heading on phones, pricing cards; 2 variants each, all recommending A) and opened it. 0 denials.
- **Picks**, made with the page's own buttons (`ev/pick-out.txt`): items 1 to 3 accepted as recommended, item 4 (the last) denied, as in earlier runs.
- **B2:** applied items 1 to 3 and left the pricing cards alone. It re-captured 1280 and 390 and reported that the phone layout is now exactly 390 px. One denial, a `python3 -c` rewrite of the ERB file, which it redid with Edit. It flagged that the new feature descriptions are placeholder copy it wrote.
- **C1:** `git add -A`, commit, `git push -u origin HEAD` and `gh pr create` in one command, all matched by the `--commit` rules. 0 denials.
- **C2 (pr-qa):**
  - It made a base worktree and asked for `bundle install --gemfile .proofs/base/rails/Gemfile`, which was denied. The base booted anyway on the gems B1 had installed, and it said so.
  - It captured both sides through `with_server` at 390, **768, 992** and 1440 (Bootstrap's `md` and `lg` breakpoints). The base side at 390 hit the same 407 px guard, so main's phone numbers are missing; it called the overflow fix "a hunch" and asked for a real-phone check.
  - It ran the findings check and `--smoke`, opened the page and removed the worktree.
  - **Verdict: "Look first", send back.** It found the mid-word breaks in the new feature cards ("authenticat / ion", 3 at 1440 and 4 at 992, against 0 and 1 on main) and 11.2 px new text. It also said the PR title understates the change.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The hero is now split, with the headline and buttons on the left and the dashboard preview on the right, and the eight features are cards with one-line descriptions. The pricing heading is a smaller `h2` on phones, so the 17 px sideways overflow is gone: `scrollWidth` was 407 at 390 before and 375 after (390 minus the scroll bar). At 1440 the feature cards are too narrow and break words mid-word.

Other pages: `screens/design-review-page-*` and `screens/pr-qa-page-*` (both `scrollWidth` equal to the viewport at 1440 and 390). The pages themselves are in `pages/`.

## 4. Vue run 1's problems

| Vue run 1 problem | Here | Evidence |
|---|---|---|
| 1. `--project` rules missed `npx vue-tsc --noEmit` | **Gone.** The generator run on the Vue app in this clone now prints `npx vue-tsc --noEmit`, `npx vue-tsc --build` and the named `npm run build/test/lint/type-check/typecheck/check` rules. On this Rails app it prints Ruby rules instead. No session here needed a type check. | `evidence/allow-settings.json`; generator re-run on `repo/vue` |
| 2. Picker started on Variant A even when B was recommended | **Not tested.** Every item recommended Variant A, which is also the first option, so the default and the recommendation could not be told apart. `engine.js` 1.6.2 now falls back to the recommended variant ("The user's pick, else the spec's selected, else the recommended variant"). | `ev/pick-out.txt`, `pages/design-review.html` |
| 3. pr-qa page was 14.1 MB | **Gone.** `pages/pr-qa.html` is 0.88 MB, with six WebP images and no PNGs, for four widths. | `pages/pr-qa.html` |
| 4. `@file:` paths resolved relative to the spec file | **Not tested.** The spec used no `@file:` paths, and there were no spec errors. | `repo/.proofs/design-review/spec.json` (not committed) |
| 5. Review page frame cramped at 390 | **Gone.** Both pages have `scrollWidth` 390 at 390. The header wraps the project and session name onto two lines cleanly. Minor leftover: the pr-qa header leaves a stray "·" separator at the end of each wrapped line. | `screens/design-review-page-390.png`, `screens/pr-qa-page-390.png` |

**npm and JavaScript dev-server assumptions:** none seen. `with_server` started `bin/rails server -p <n>` and waited for HTTP 200 in both sessions. Ruby rules matched what the sessions typed, except the two cases in new problems 3 and 4. The sessions used ports 3311 and 3412, not the app's documented 3314. Both were free, so nothing broke.

## 5. New problems, worst first

1. **The capture's width guard treats a real sideways overflow as a broken capture, so the phone numbers are thrown away exactly when the page has a phone bug.**
   - `capture.cjs` emulates a phone, and an emulated phone widens its layout to fit content that is too wide, the same way a real phone zooms out. On this page that gave `innerWidth` 407 at a 390 viewport. Line 346 then says "the capture is not trustworthy", stops the 390 run and exits 3.
   - This happened in design-review (B1) and on the base side of pr-qa (C2). Design-review still reported the overflow plainly, but had no phone text-size or tap-target numbers. pr-qa could not show "17 px overflow before, none after" for the very change the PR makes, and called it a hunch.
   - *Proposed fix:* when emulating a phone and `innerWidth` is greater than the viewport, record it as a failing measure ("the layout is 407 px, 17 px wider than the 390 px screen; a phone zooms out to fit") and keep measuring. Better still, measure at the requested width with `isMobile` off for the overflow numbers. Keep "not trustworthy" for real capture faults, such as a layout narrower than asked or a wrong pixel ratio.
2. **Design-review built a layout with mid-word breaks and did not notice; pr-qa did.**
   - In B2 the new feature cards are so narrow at 992 and 1440 that "Devise authentication" breaks as "authenticat / ion" (`screens/app-after-1440.png`). B2 re-captured and said both widths looked right.
   - pr-qa's findings check caught it at once (3 breaks at 1440, 4 at 992) and sent the PR back. The developer would have merged a visible bug if they had stopped after design-review.
   - *Proposed fix:* after building, have design-review run the same findings check pr-qa uses (mid-word breaks, text below the floor) on its after-capture at every width it captured. Report any new failures before saying the picks are built.
3. **pr-qa's base checkout cannot install gems without an approval.** The `--project` block allows only the exact `bundle install`, but pr-qa ran `bundle install --gemfile .proofs/base/rails/Gemfile`. It got away with it because B1 had installed the same gems globally. An app that keeps gems in `vendor/bundle`, or a PR that changes `Gemfile.lock`, would leave the base unable to boot. *Proposed fix:* add `Bash(bundle install --gemfile .proofs/base/*)`, or have pr-qa run `bundle install` with `BUNDLE_GEMFILE` set through `with_server.py --cwd`, which the rules already cover.
4. **pr-qa's first command does not match its own rule.** It ran `printenv PROOFS_PAGES PROOFS_BASE_DIR; ls -a; git rev-parse --show-toplevel`, but the rule is `printenv PROOFS_BASE_DIR` alone. It was denied, and the session split it up and went on with no approval. It costs a round trip on every pr-qa run. *Proposed fix:* say in the skill to run `printenv PROOFS_BASE_DIR` on its own, or add the two-variable form to the block.
5. **Minor: placeholder copy rides into the PR.** Design-review wrote eight one-line feature descriptions and flagged them as needing approval. The developer accepted the item, B2 built them and C1 committed them under the title "Update landing page view and styles". pr-qa then said the title understates the change. *Proposed fix:* when an accepted variant carries new copy the user has not seen as text, have design-review list that copy in its build reply and in the working log as "needs your OK".
6. **Minor: stray separators in the pr-qa header at 390.** The "·" between the project, session and repo stays at the end of a wrapped line. *Proposed fix:* hide the separator when its neighbor wraps (for example, use flex gap instead of text dots).

## 6. Harness problems (not Proofs)

- **The brief says the app keeps gems in `vendor/bundle` "per its README"; it doesn't.** The README and `CLAUDE.md` say plain `bundle install`, so B1 installed the gems into the laptop's global Ruby 3.4.9 gem folder. That is why pr-qa's base booted without its own install. This is left on the laptop.
- **My before and after shots came from a separate copy** (`git archive` of the clone) with its own `vendor/bundle` on port 3399, so I never installed gems for the session. The after copy got B2's two changed files. The copy was deleted afterwards.
- **Waiting on the turns:** my tool moves any command it is waiting on to the background after 3 minutes. So `evidence/turn.sh` ran detached with `nohup`, and I waited in foreground loops of under 3 minutes, plus a monitor for B1 and B2. The hang guard inside `turn.sh` (10 minutes idle, 25 per turn) was never hit.
- **The run was handed back once while B2 was running** (my tool asked for the report early). The coordinator resumed it. No turn was affected.
- **The privacy grep of the clone had one hit:** `vue/runs/vue-run1-20261123-1242/pages/pr-qa.html`, already on `main`. It is the chance match inside base64 data that Vue run 1 documented. The run folder and the inside of every `.gz` are clean.
- **The transcripts held the scratch folder in a dashed form** (`-Users-<name>-...-<project>-<uuid>-scratchpad`), which my first scrub missed. A second pass replaced it with `PROJECT-SCRATCH`.
- **`meta.json` stayed outside the clone** (written through `PIW_META`, `evidence/clean-claude`). Before session C, I moved `.proofs/capture/review.json` and `.proofs/server.log` out of the clone, as the brief says.
- **C1 used `git add -A`.** It picked up only the two app files, because `.proofs/` is excluded in the clone's `.git/info/exclude`.
