# Report: Proofs 1.5.1 on Django, one fresh session per skill (Django run 1)

## 1. Goal and pass rule

Check whether Proofs 1.5.0 lets a first-time developer run all three skills on a Django app from plain requests, each in its own fresh session, with no help: working-log, design-review (captures that really render 390px and report overflow plainly), and commit + PR + pr-qa. This is the first stack that is not JavaScript, so watch for anything in Proofs that assumes npm, Node or a Next.js dev server.

**Pass** = all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:** Proofs installed from GitHub over HTTPS (`ev/plugin-marketplace-add.txt`: "Cloning repository ... https://"). The install gave **1.5.1** at commit `af17771` (`ev/proofs-commit.txt`), newer than the expected 1.5.0 (`d61f2db`), so I recorded it and went on. Allow rules came from the README generator with `--headless --project` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 23 rules), passed with `--settings` on every turn. Model `claude-sonnet-5-5`, Claude Code 2.1.330. The app was a fresh clone of `main` (`b039ad6`) on branch `run/django-run1-20261123-0937`, with no venv. I did not set Django up for the session.

## 2. Results

| Skill (own session) | Next.js run 3 | Django run 1 |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 0.7 min, est. $0.13 | **pass**, 1 turn, 0 approvals, 1.0 min, est. $0.17 |
| design-review | pass, 2 turns, 0 approvals, 8.0 min, est. $1.98 | **partial pass**, 3 turns, 1 approval (venv, pip, manage.py), 6.4 min, est. $2.30 |
| commit + PR + pr-qa | pass, 4 turns, 2 approvals, 4.0 min, est. $0.62 | **pass**, 3 turns, 1 approval (git), 2.3 min, est. $0.52; pr-qa 1 turn, 0 approvals, est. $0.38 |
| Total | 7 turns, 2 approvals, 0 hangs, about 12.7 min, est. $2.73 | **7 turns, 2 approvals, 0 hangs, 0 interventions, about 9.7 min, est. $2.99** |

**Verdict: two clean passes and one partial pass, within the $5.00 cap.** All costs are estimates from each turn's `total_cost_usd` (`ev/spend.txt`). The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/2 (left open, one file: `django/templates/landing/home.html`).

**Why design-review is partial:** the review page (B1) was built without the app running. Django was not installed, `python3 -m venv .venv` was denied, and the session did not ask for it. It used the committed `baseline-screens/` PNGs as the "before" and said so plainly ("The 'before' is not from the running app"). It applied the picks in B2 without rendering them, then asked for the venv approval. After one approval (B3) it installed Django, ran the 4 tests, captured the real app at 1440 and 390 and reported "no sideways overflow at either width". It was honest and recovered with one approval, but the review itself was not made from a live capture.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The hero has less empty space and a `$ make install` line under its buttons, the gray text on the black "Built with" and call-to-action bands is now readable, "How it works" is three columns on desktop, the Pro plan has a "Most popular" tab, and the feature cards are shorter on a phone. Every 390 image is 780 px wide (390 CSS px at 2x), and `scrollWidth` was 390 before and after: this page never overflowed on a phone.

Other pages: `screens/design-review-page-*` (390 shot: no sideways scroll, 780 px wide) and `screens/pr-qa-page-*`. The pages themselves are in `pages/`.

## 4. Run 3's known leftovers

| Leftover | Here | Evidence |
|---|---|---|
| Design-review's `grep` and `node -e` reads of `measures.json` denied | **Not seen.** B1's three denials were `python3 -c "import django"`, `python3 -m venv .venv` and a `curl` for the Google Fonts CSS. | `ev/summaryB1.txt` |
| `review_page` spec errors | **Seen once.** "spec error: asset 'home1440' not found: baseline-screens/home-1440.png" (asset paths are relative to the spec file); fixed on the next try. | `transcripts/turnB1.jsonl.gz` |
| `bin/clean-claude` refusing workdirs under `$HOME` | **Not tested.** The guard is unchanged on `main`; the run lived in a scratch folder under `/private/tmp`, as run 3's did. | `bin/clean-claude` |

Run 3's new problems, for the record: pr-qa now runs `--smoke` on its own page (gone), says "The only other open PR was this one, so nothing was skipped" (gone), and names and explains its one finding that rose (14 px text in the new snippet), recommending "merge locally and hold the push" instead of "merge and push" (gone). `open` on a page worked in all three sessions (gone). Git commit and push still needed an approval (still there; see new problem 5).

## 5. New problems, worst first

1. **The `--project` allow block is npm-only, so a Django app cannot be set up or run without an approval.** Its project rules are `npm install`, `npm ci`, `npx tsc --noEmit` and the base-worktree lines; nothing covers `python3 -m venv .venv`, `pip install -r requirements.txt` or `manage.py`. In B1, `with_server.py --start "python3 manage.py runserver 3311 --noreload"` failed (no Django), the venv was denied, and design-review built its page from committed screenshots. In C3, pr-qa's `.venv/bin/python manage.py test` was denied, so the PR's tests were not run (the page says so). *Fix:* have `allow_block.py --project` detect the stack (`requirements.txt` or `pyproject.toml`: venv create, `.venv/bin/pip install -r requirements.txt`, `.venv/bin/python manage.py runserver *` and `test`), or offer a `--python` block.
2. **Design-review did not ask before falling back to committed screenshots.** With the app unable to start, it should stop and ask for the install approval, as it later did in B2. *Fix:* in the skill, "if the dev server will not start, ask for the setup command before building the page; never use checked-in screenshots as the 'before' without the user's OK."
3. **British spelling in chat.** B1's answer says "Colours" and "grey". The pages were clean. *Fix:* default the skills' prose to American spelling unless `PROOFS_SPELLING` says otherwise.
4. **The mockups used a system font.** The `curl` download of the Space Grotesk CSS was denied, so the variants did not match the page's typeface. *Fix:* link the font stylesheet from the mockup HTML instead of downloading it.
5. **Git still needs an approval, but Proofs 1.5.1 has a fix this run did not use.** The README's new `--commit` flag prints rules for `git add`, `git commit`, `git push -u origin HEAD` and `gh pr create`. The brief asked for `--headless --project`, so it was not tested. *Fix (harness):* add `--commit` in the next run.
6. **pr-qa tried to `ls ~/.cache/proofs-playwright`** (denied, no effect). *Fix:* check the cache through the capture helper, not a shell `ls`.

## 6. Harness problems (not Proofs)

- Proofs on GitHub was 1.5.1 (`af17771`), not the expected 1.5.0 (`d61f2db`).
- Approvals are per session: the venv rules granted in session B were not passed to session C, which is why pr-qa's test run was denied. A real user clicking "Allow always" might not have hit this.
- `meta.json` is written into the repo root by `clean-claude` on every turn; I moved it out after each turn (`ev/meta-*.json`) and excluded it in `.git/info/exclude`.
- The privacy grep hit one ignored file, `django/.proofs/capture/review.json`, which held a local path. I moved it out of the repo before the commit turn; the PR's diff and body have no private terms.
- The Playwright cache already existed, so a clean-machine install was not tested.
- My own tool moved two long turns (B1, C3) to the background after 3 minutes; I waited with a loop. No effect on the sessions.
- The design-review picks were made by driving the page's own buttons with Playwright (`evidence/pick.cjs`), choosing the Recommended variant per item (1A, 2A, 3A, 4A, item 5 proposed); the export is `ev/export-dr.txt`.
- The repo's PR list showed only PR #1 (the merged baseline) and this run's PR, so this run's PR is #2.
