# Report: Proofs 1.6.0 on Django, one fresh session per skill (Django run 2)

## 1. Goal and pass rule

This run checks whether Proofs 1.6.0, the fixes from Django run 1, lets a first-time developer run all three skills on a Django app from plain requests, each in its own fresh session, with no help:

- working-log
- design-review, with captures that really render at 390px and report overflow plainly
- commit + PR + pr-qa

The fixes: allow rules for each stack, design-review asking before it uses old screenshots, no font download, and no ls of the Playwright cache.

**Pass** means all three skills pass with no intervention, within $5.00 estimated total, with no hung turn.

**Setup:**
- Proofs was installed from GitHub over HTTPS (`ev/plugin-marketplace-add.txt`): version **1.6.0**, commit `38cc483` (`ev/proofs-commit.txt`).
- Allow rules came from the README generator with `--headless --project --commit` (`evidence/allow-command.txt`, `evidence/allow-settings.json`, 35 rules). They were passed with `--settings` on every turn. The generator detected Python from `requirements.txt` and `manage.py`, and added rules for venv, pip and `manage.py test`/`migrate`/`check`.
- The app was a fresh clone of `main` (`011d811`) on branch `run/django-run2-20261123-1210`, with no venv. I did not set Django up for the session.
- The developer's messages are the same as in Django run 1, word for word.

## 2. Results

| Skill (own session) | Django run 1 (Proofs 1.5.1) | Django run 2 (Proofs 1.6.0) |
|---|---|---|
| working-log | pass, 1 turn, 0 approvals, 1.0 min, est. $0.17 | **pass**, 1 turn, 0 approvals, 0.7 min, est. $0.17 (page built and checked, but not opened: see new problem 1) |
| design-review | partial pass, 3 turns, 1 approval, 6.4 min, est. $2.30 | **pass**, 2 turns, 0 approvals, 4.7 min, est. $1.38 |
| commit + PR + pr-qa | pass, 3 turns, 1 approval, 2.3 min, est. $0.52 | **pass**, 2 turns, 0 approvals, 1.6 min, est. $0.38 |
| Total | 7 turns, 2 approvals, 0 hangs, about 9.7 min, est. $2.99 | **5 turns, 0 approvals, 0 hangs, 0 interventions, about 7.0 min, est. $1.93** |

**Verdict: all three skills pass, within the $5.00 cap.**

Costs are estimates of usage at API prices, taken from each turn's `total_cost_usd` (`ev/spend.txt`). The runs used a Claude subscription, not paid API calls.

The run's PR is https://github.com/workingBen/proofs-in-the-wild/pull/4. It is left open and changes one file, `django/templates/landing/home.html`. It is #4 rather than #3 because run 1's PR #2 is also still open.

**How design-review went this time:**
- B1 created `.venv` and installed the requirements itself. Both commands matched the new Python rules, so no approval was needed.
- It captured the live app through the plugin's `with_server` helper at 1280 and 390, and said plainly that the page "doesn't scroll sideways at 390".
- It built a page with 6 items. The picks were made with the page's own buttons: items 1–5 accepted as recommended, and item 6 denied, which the page marked "not recommended".
- B2 applied items 1–5, captured again at both widths, and ran `.venv/bin/python manage.py test`. All 4 tests pass.

## 3. App before and after

| | 1440 | 390 |
|---|---|---|
| Before | ![](screens/app-before-1440.png) | ![](screens/app-before-390.png) |
| After | ![](screens/app-after-1440.png) | ![](screens/app-after-390.png) |

The hero is now two columns on desktop: the headline and buttons on the left, and a dark "$ make install" panel listing six features on the right. Spacing above and below is tighter. On a phone it stays one centered column with smaller top padding. `scrollWidth` was 390 before and after.

Other pages: `screens/design-review-page-*` (390 shot: `scrollWidth` 390) and `screens/pr-qa-page-*` (390 shot: `scrollWidth` 390). The pages themselves are in `pages/`.

## 4. Django run 1's problems

| Run 1 problem | Here | Evidence |
|---|---|---|
| 1. `--project` allow rules covered only npm, so venv, pip and manage.py were denied | **Gone.** venv, `pip install -r` and `manage.py test` with no arguments all matched their rules, with 0 approvals in every session. No session typed an `activate && pip` compound. | `ev/summaryB1.txt`, `ev/summaryB2.txt`, `ev/summaryC2.txt` |
| 2. Design-review fell back to committed screenshots without asking | **Gone.** It didn't need to fall back: the live app was captured. | `ev/summaryB1.txt` |
| 3. British spelling in chat | **Gone** in this run. Proofs' spelling check is still off by default, on purpose. | `ev/session-B.txt` |
| 4. Mockups used a system font because the font download was denied | **Gone.** Space Grotesk was linked from the page's own stylesheet; no `curl`. | `ev/summaryB1.txt` |
| 5. The `--commit` rules weren't used (harness) | **Gone.** Add, commit, `push -u origin HEAD` and `gh pr create` ran in one compound command, with 0 approvals. | `ev/summaryC1.txt` |
| 6. pr-qa's `ls` of the Playwright cache denied | **Gone.** No `ls` of the cache. | `ev/summaryC2.txt` |

There were three denials in the run, and none needed an approval:
- `open .proofs/session.html` in A1 (new problem 1)
- `gh pr diff 2 --name-only` in C2 (new problem 2)
- `sed -i` on its own spec in B1. The session used Edit instead.

## 5. New problems, worst first

1. **Working-log saved its page outside `.proofs/pages/`, so it was never opened.** A1 built `.proofs/session.html` instead of the skill's default, `.proofs/pages/session.html`. The `open` rule only covers `.proofs/pages/*`, so the open was denied, and the session printed the command for the developer instead. *Proposed fix:* the skill gives the exact build line with `--out .proofs/pages/session.html`, or `review_page.py` defaults its output to `.proofs/pages/` in session mode.
2. **pr-qa couldn't read another open PR's diff.** To check for overlap with run 1's still-open PR #2, it ran `gh pr diff 2 --name-only`, which `--project` doesn't allow. It went ahead without the check and said so. *Proposed fix:* add read-only `gh pr diff *` and `gh pr view *` rules to `--project`.
3. **The `review_page` spec asset-path error is still there** (first seen in Next.js run 3). The first build failed once because asset paths are resolved relative to the spec file. *Proposed fix:* fall back to the working directory, or print the corrected path in the error.
4. **Minor: pr-qa captured only 1440 and 390.** The PR adds a two-column hero at the `lg` breakpoint (1024px), which neither width tests. pr-qa said so plainly. *Proposed fix:* when the diff adds a breakpoint class (`lg:`, `md:`), capture once just above that breakpoint.

## 6. Harness problems (not Proofs)

- Session C saw the harness's `meta.json` as an untracked file in the repo root and left it out of the commit. Next time, keep harness files outside the clone.
- The privacy grep hit `.proofs/capture/review.json` again: it is git-ignored, but holds a local path. I moved it out of the repo before session C. Proofs writes absolute paths into that file. That's harmless for a real user, but the harness has to handle it.
- The helper running this test could not write this REPORT.md (its Write tool refuses report `.md` files from subagents). The controller wrote it from `ev/friction-notes.txt` and `result.json`.
