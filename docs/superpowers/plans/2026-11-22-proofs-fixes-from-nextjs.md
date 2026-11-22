# Proofs Fixes from the Next.js Run: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the seven problems Ben marked FIX NOW (1 perms, 2 server, 3 smoke, 4 live-app, 5 not-measured, 6 worktree, 9 spelling) from the Proofs 1.1.2 Next.js hand run, so a rerun shows each friction line closed.

**Architecture:** Four PRs on `workingBen/proofs`, merged in order A → B → C → D. **A** makes every plugin script run through `${CLAUDE_PLUGIN_ROOT}` and pre-approves the safe ones (skill `allowed-tools` plus a README allow block). **B** adds one stdlib Python helper that starts a dev server, waits for it, runs the capture and always stops the server, and points design-review and pr-qa at it. **C** makes the page builder's `--smoke` fall back to installed Google Chrome and warn on British spellings. **D** makes `pr_qa_findings.py` say "not measured" instead of "clean".

**Tech Stack:** Python 3 stdlib (`unittest`, `subprocess`, `signal`, `urllib`), Node 22, Playwright 1.61.1 (npm package only, `channel: "chrome"`), Claude Code 2.1.330 plugin skills.

**Spec:** `$SCRATCH_ROOT/scratchpad/piw/nextjs/runs/nextjs-hand-20261121-2039/REPORT.md` (problems 1–6, 9; the "Fix:" line of each is the approved direction). Evidence: `friction.md` beside it. Problems 7 (ssh) and 8 (merge-rec) are LATER and are not in this plan.

**Repo:** clone at `$SCRATCH_ROOT/scratchpad/gh/proofs` (below: `$PROOFS`). Planned against `origin/main` = `9d8dadb` **plus PR #28** (merged 2026-11-22; main's history was then rewritten for author emails, so today's main is `7060819` with the same content) (`origin/fix/chrome-code-sign-clone`, `627361b`: plugin 1.1.3, design-review 1.6.2, pr-qa 1.5.1, the `MacAppCodeSignClone` flag in both SKILL.md files). Do not start PR A until #28 is merged.

## Friction lines each PR closes

| PR | Branch | Problem (REPORT.md) | friction.md line it closes |
|---|---|---|---|
| A | `fix/allow-proofs` | 1 perms | #2 "The plugin cannot read its own files in `-p` mode. Every Proofs script needs an approval." |
| B | `fix/capture-helper` | 2 server, 4 live-app, 6 worktree | #1 "A session-started dev server keeps a `-p` turn from ever exiting"; #4 "The design review never looked at the running app"; #5 (first sentence: Turbopack through a symlinked `node_modules`); #6 "The session wanted the `main` worktree outside the repo" |
| C | `fix/builder-smoke-spelling` | 3 smoke, 9 spelling | #3 "No browser automation, so the page self-checks were skipped, plus a wrong claim about Chrome"; #11 "The working-log page uses the British spelling 'behaviour'" |
| D | `fix/findings-not-measured` | 5 not-measured | #12 "The pr-qa evidence says 'clean' while the page says 'Look first'" |

**Why grouped this way:** 2, 4 and 6 all rewrite the screenshot sections of `skills/design-review/SKILL.md` and `skills/pr-qa/SKILL.md` around one new helper; splitting them would make three PRs conflict on the same paragraphs. 3 and 9 both change `shared/review_page/review_page.py`, `tests/test_review_page.py` and `reference/review-page.md`. 1 touches every script-running SKILL.md, so it goes first and alone. 5 is a self-contained script change.

**Order and branching:** each branch is made off a freshly fetched `origin/main` **after the previous PR merges** (A before B because B's helper must be written in A's `${CLAUDE_PLUGIN_ROOT}` form and appears in A's never-pre-approved list; C and D also touch files A rewrites). If Ben wants C and D in parallel with B, branch them off main after A merges; they share no file with B except `skills/pr-qa/SKILL.md` (D adds one paragraph), which rebases cleanly.

## Where the approved fixes had to change

- **Problem 1, "one rule covers all of them": not workable as written.** A single wildcard over the plugin root (`Bash(python3 <root>/*)`) would also pre-approve B's capture helper, whose `--start` argument is an arbitrary shell command, and the scripts that rewrite `TODO.md`, edit `.claude/settings.json` or call GitHub with the user's token. **Closest workable version:** every skill still calls every script through `${CLAUDE_PLUGIN_ROOT}` (so one *convention* covers all), and the allow rules name each safe script individually. Five scripts stay prompting on purpose (`NEVER_PREAPPROVED` in Task 2). The README block carries an optional, clearly labeled extra line for the capture helper for headless runs.
- **Problem 1, "copy-paste block": partly workable.** Claude Code expands `~/` in `Read(...)` rules but, as far as the docs show, matches `Bash(...)` rules against the command text literally, and the command text will hold the substituted absolute path (`/Users/<name>/...`). So the Read line can be copied as is; the Bash lines must contain the user's home folder. The README shows the block with `~` and one command that prints it filled in for this machine (`shared/allow_block.py`). Task 1 checks whether `~` works in Bash rules; if it does, drop the generator and keep the plain block.
- **Problem 9, "change the wording": nothing to change in the repo.** `grep -rni behaviour` over `skills/ shared/ reference/ README.md` finds nothing; the word was the session's own text on its page. The fix that closes friction #11 is therefore the builder warning (Task 9), plus a repo test that keeps Proofs' own text American.

## Ben's decisions (2026-11-21)

- Scripts that run without asking: page builders and readers (review_page.py, pr_qa_page.py, pr_qa_findings.py, pr_qa_plan.py, todos_page.py, visual-qa capture.cjs). Keep asking: with_server.py, todos_apply.py, todos_adopt.py, install_session_hook.py, pr_qa_collect.py.
- Capture helper: an optional, clearly labeled extra README line for unattended runs, not in the standard block.
- Spelling warning: off by default; opt in with PROOFS_SPELLING=american.
- Real `claude -p` permission tests on Ben's account: approved (a few short runs).

## Global Constraints

- **Spend cap: $3.00 total for every real `claude -p` run in this plan (Ben, 2026-11-21).** Keep a running total in `$SCRATCH_ROOT/scratchpad/claude-spend.txt` (one line per run: date, task, `total_cost_usd` from the run's stream-json `result` event). Pass `--max-budget-usd <remaining>` on every run, where remaining = 3.00 minus the file's total. If remaining is under $0.25, do not start the run: record the check as not run (budget) in your report and stop. Use `--model sonnet` for these runs. The cap covers only these test runs; building and reviewing are not in it.

- American English in every line written: code, comments, docs, test names, changelogs, commit messages.
- Every Chrome command line in new code or docs carries `--disable-features=MacAppCodeSignClone` (Playwright launches included: pass it in `args`).
- No GitHub Actions runs. Do not add the `ci` label, do not use **Run workflow**, do not add `push`/`pull_request` triggers. Tests run locally.
- No browser download anywhere: Playwright is the npm package only, installed with `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`, and launched with `channel: "chrome"` (installed Google Chrome) when the bundled browser is absent.
- Python 3 standard library only in shipped scripts (repo rule: README "Python 3 ... standard library").
- Shipped paths (`skills/`, `shared/`, `reference/`, `hooks/`) need version bumps: bump each changed SKILL.md's `version:` (minor for new behavior, patch for fixes) and put a matching first entry in its `CHANGELOG.md` (`- **X.Y.Z** (2026-11-22): ...`, date in Pacific time). Never hand-edit `.claude-plugin/plugin.json`: the pre-commit hook (`bin/bump-version`) does it. Run `bin/install-hooks` once in the clone before the first commit (hooks live in the shared `.git`, so worktrees get them too).
- `bin/privacy-scan` runs in the hook and rejects `/Users/<x>` and `/home/<x>` paths, `PR #n`, `(#n)` and `pull/n` in shipped files and tests. Use paths like `/opt/claude/plugins/cache/proofs/proofs/9.9.9` or a `tempfile` path in tests; never cite PR numbers in changelogs. It reads the deny list from `~/.config/proofs/deny.txt`.
- Do not change any skill's `description:` (trigger evals in `evals/` stay valid; they do not need a rerun).
- One worktree per PR: `git -C $PROOFS fetch origin && git -C $PROOFS worktree add ../proofs-<branch> -b <branch> origin/main`. Stage explicit paths only; never `git add -A`.
- **The local suite** (run from the worktree root; this is the merge gate, say in the PR body that it ran and its result):

  ```bash
  python3 -m unittest discover -s tests && \
  python3 -m unittest discover skills/pr-qa/tests && \
  python3 -m unittest discover skills/todos/tests && \
  python3 bin/check-skills && python3 bin/privacy-scan --all
  ```

  With a browser stack for the click-through and jsdom tests (no browser download):

  ```bash
  PW="$HOME/.cache/proofs-playwright"
  PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --prefix "$PW" playwright@1.61.1 jsdom
  export NODE_PATH="$PW/node_modules"
  export PROOFS_PLAYWRIGHT="$PW/node_modules/playwright"   # only after PR C is merged
  ```

  Before PR C merges, leave `PROOFS_PLAYWRIGHT` unset: the click-through tests then skip instead of failing on the missing bundled Chromium. Say so in the PR body.
- Run tests in the foreground, never in the background.
- Each PR is pushed with `git push origin <branch>` and opened with `gh pr create` (body ends with the attribution block the session supplies). Merging is Ben's call, not this plan's.

## Review Focus

1. **The harness or the user kills Claude mid-capture (the run's watchdog did this on T9, T13, T15).** Because the helper puts the server in its own session, killing Claude no longer kills the server for free. Expected: the server still stops. Pinned by Task 5's `test_parent_death_stops_server` and `test_stale_pidfile_is_reaped`.
2. **The dev server answers, but with HTTP 500** (Turbopack through a symlinked `node_modules`, friction #5). Expected: the helper treats 5xx as not ready, and on timeout says "answered 500" rather than taking screenshots of an error page. Pinned by Task 5's `test_server_answering_500_is_not_ready`.
3. **Something else already answers on the port** (another project or session). Expected: the helper does not start or stop anything, and says plainly which URL it reused and that it did not start it. Pinned by Task 5's `test_already_running_server_is_left_alone`.
4. **Playwright is installed but there is neither a bundled Chromium nor Google Chrome** (a Linux box). Expected: `--smoke` exits 2 with one line saying how to get a browser, not a stack trace and not a silent pass. Pinned by Task 8's `test_launch_reports_how_to_get_a_browser_when_both_fail`.
5. **A British word inside a spec's CSS, URL or asset name** (`.grey-card`, `/colour-guide`, a font called "Centre"). Expected: no warning; only reader-visible text is checked. Pinned by Task 9's `test_spelling_ignores_css_urls_and_assets`.

---

## PR A: `fix/allow-proofs` (problem 1, closes friction #2)

### Task 1: Confirm how Claude Code grants plugin reads and scripts (spike, no commit)

**Files:** none committed. Notes go in PR A's body under "Permission spike".

**Interfaces:**
- Produces: four yes/no answers Tasks 2–4 depend on: (Q1) does `allowed-tools` in a plugin SKILL.md, written as a YAML list with `${CLAUDE_PLUGIN_ROOT}`, pre-approve a matching Bash call in `-p` mode; (Q2) does `Read(/${CLAUDE_PLUGIN_ROOT}/**)` there (which substitutes to `//<abs path>/**`) pre-approve Read; (Q3) does `Read(~/.claude/plugins/cache/proofs/**)` in a `--settings` file pre-approve reads of the installed plugin; (Q4) does `~` in a `Bash(...)` rule match a command written with the absolute home path.

- [ ] **Step 1: Baseline denial count**

  In an empty temp git repo (`mktemp -d`, `git init`), run:
  ```bash
  claude -p --plugin-dir "$PROOFS" --setting-sources project --output-format json \
    "Use the proofs:working-log skill to make a session page for a session named spike, in file mode. Read the plugin's reference files first." \
    < /dev/null > base.json
  python3 -c 'import json;d=json.load(open("base.json"));print(len(d.get("permission_denials",[])))'
  ```
  Expected: a number above 0 (this reproduces friction #2).

- [ ] **Step 2: Q1 and Q2**

  Copy `$PROOFS` to a scratch folder, add to that copy's `skills/working-log/SKILL.md` frontmatter:
  ```yaml
  allowed-tools:
    - Read(/${CLAUDE_PLUGIN_ROOT}/**)
    - Bash(python3 ${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py *)
  ```
  and change its build line to `python3 ${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py spec.json --out session.html`. Rerun Step 1 with `--plugin-dir <copy>`. Expected: denials drop to 0 for Read under the plugin and for `review_page.py`. Record any denial that remains and its tool input.

- [ ] **Step 3: Q3 and Q4**

  Write `s.json` with `{"permissions":{"allow":["Read(~/.claude/plugins/cache/proofs/**)","Bash(python3 ~/.claude/plugins/cache/proofs/proofs/*/shared/review_page/review_page.py *)"]}}`. Run, with no `--plugin-dir`:
  ```bash
  claude -p --setting-sources project --settings s.json --output-format json \
    "Read $HOME/.claude/plugins/cache/proofs/proofs/1.1.2/reference/review-page.md, then run: python3 $HOME/.claude/plugins/cache/proofs/proofs/1.1.2/shared/review_page/review_page.py --help" < /dev/null > q34.json
  ```
  Expected: the Read is not denied (Q3 yes). The Bash call is denied if `~` is not expanded in Bash rules (Q4 no). Then replace `~` with the literal home path in the Bash rule and rerun: expected no denials.

- [ ] **Step 4: Decide**

  If Q1 or Q2 is no, keep Tasks 2–3 (the convention still matters for the README rules) but say in the PR body that `allowed-tools` did not pre-approve in `-p`. If Q4 is yes, drop Task 4's `allow_block.py` and its README command, and keep only the plain copy-paste block. Nothing is committed in this task.

### Task 2: `bin/check-skills` enforces plugin-root script calls and safe allow rules

**Files:**
- Modify: `bin/check-skills`
- Test: `tests/test_check_skills.py`

**Interfaces:**
- Produces (in `bin/check-skills`):
  - `allowed_tools(text: str) -> list[str]`: the `allowed-tools:` entries from the frontmatter, read as YAML list items (`  - <rule>`) or as a single-line value.
  - `NEVER_PREAPPROVED = {"shared/capture/with_server.py", "skills/todos/scripts/todos_apply.py", "skills/todos/scripts/todos_adopt.py", "skills/pr-qa/scripts/install_session_hook.py", "skills/pr-qa/scripts/pr_qa_collect.py"}` (paths relative to the plugin root).
  - `READ_RULE = "Read(/${CLAUDE_PLUGIN_ROOT}/**)"`.
  - `rule_matches(rule: str, command: str) -> bool`: Claude Code's Bash wildcard semantics as documented: `*` matches any text; a trailing ` *` that is the only wildcard also matches the bare command.
  - `PLUGIN_CMD`: regex for `(python3|node) ${CLAUDE_PLUGIN_ROOT}/<path>.(py|cjs|js|sh)` invocations.

- [ ] **Step 1: Write the failing tests** (class `PluginRootScripts` in `tests/test_check_skills.py`, using the existing `CheckCase` helpers; the temp tree gets the named script files created so path existence can pass)

  ```python
  def test_relative_script_call_is_rejected(self):
      # body: "python3 ../../shared/review_page/review_page.py spec.json --out p.html"
      # expect returncode 1 and "run plugin scripts through ${CLAUDE_PLUGIN_ROOT}" in stdout
  def test_skill_folder_relative_script_call_is_rejected(self):
      # body: "python3 scripts/todos_page.py" -> same message
  def test_plugin_root_call_to_missing_file_is_rejected(self):
      # "python3 ${CLAUDE_PLUGIN_ROOT}/shared/nope.py" -> "path ${CLAUDE_PLUGIN_ROOT}/shared/nope.py does not exist"
  def test_quoted_plugin_root_call_is_rejected(self):
      # 'python3 "${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py" x' -> "unquoted" in stdout
  def test_call_not_covered_by_allowed_tools_is_rejected(self):
      # body calls review_page.py, frontmatter has no allowed-tools -> "not covered by allowed-tools"
  def test_covered_call_passes(self):
      # allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py *) + READ_RULE -> returncode 0
  def test_never_preapproved_script_may_be_called_uncovered(self):
      # body calls ${CLAUDE_PLUGIN_ROOT}/skills/todos/scripts/todos_apply.py, no rule -> returncode 0
  def test_never_preapproved_script_in_allowed_tools_is_rejected(self):
      # allowed-tools names todos_apply.py -> "must keep prompting" in stdout
  def test_root_wildcard_rule_is_rejected(self):
      # allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/*) -> "name one script" in stdout
  def test_allowed_tools_without_read_rule_is_rejected(self):
      # a Bash rule but no READ_RULE -> "missing Read(/${CLAUDE_PLUGIN_ROOT}/**)"
  def test_rule_matches_semantics(self):
      # rule_matches("Bash(python3 /r/a.py *)", "python3 /r/a.py x --out y") is True
      # rule_matches("Bash(python3 /r/a.py *)", "python3 /r/a.py") is True
      # rule_matches("Bash(python3 /r/a.py *)", "python3 /r/a.pyc") is False
      # rule_matches("Bash(python3 /r/a.py *)", 'python3 "/r/a.py" x') is False
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_check_skills -v`
  Expected: the 11 new tests FAIL (messages absent, or `rule_matches` not importable: load it with `importlib.machinery.SourceFileLoader("check_skills", str(CHECK)).load_module()`).

- [ ] **Step 3: Implement the rules in `check(path, names)`**

  Lines inside and outside code fences both count. Path existence resolves `${CLAUDE_PLUGIN_ROOT}/` against `path.parent.parent.parent` (the repo root). Coverage is checked by substituting `${CLAUDE_PLUGIN_ROOT}` with `/opt/claude/plugins/cache/proofs/proofs/9.9.9` in both rule and command, then `rule_matches`. A skill that uses `${CLAUDE_PLUGIN_ROOT}` also needs the existing `**Needs the whole plugin.**` line (extend the `"../../" in body` condition). Existing rules stay unchanged.

- [ ] **Step 4: Run to verify they pass**

  Run: `python3 -m unittest tests.test_check_skills -v`
  Expected: all PASS. `python3 bin/check-skills` on the real tree now FAILS on the relative calls (Task 3 fixes those), which is expected at this point. Do not commit yet: Task 3 commits both together so the hook's `check-skills` passes.

### Task 3: Every skill calls its scripts through `${CLAUDE_PLUGIN_ROOT}` and pre-approves the safe ones

**Files:**
- Modify (frontmatter `allowed-tools`, invocation lines, `version:`): `skills/{article-copy-edit,design-review,photo-picker,pr-qa,qa-checklist,questions,style-guide,todos,visual-qa,working-log}/SKILL.md`
- Modify (new first entry): the same ten `CHANGELOG.md` files
- Modify: `reference/review-page.md` lines 8–13 (the command block)

**Interfaces:**
- Consumes: Task 2's rules.
- Produces: the canonical invocation forms every later task copies, unquoted:
  - `python3 ${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py <spec> --out <page>` (and `--smoke <page>`)
  - `python3 ${CLAUDE_PLUGIN_ROOT}/skills/pr-qa/scripts/<script>.py ...`
  - `python3 ${CLAUDE_PLUGIN_ROOT}/skills/todos/scripts/<script>.py ...`
  - `node ${CLAUDE_PLUGIN_ROOT}/skills/visual-qa/scripts/capture.cjs ...`

- [ ] **Step 1: Write the failing test**

  Run: `python3 bin/check-skills`
  Expected: FAIL, listing every relative call (about 25 lines across the ten skills).

- [ ] **Step 2: Rewrite the calls and add `allowed-tools`**

  Each skill's frontmatter gets `allowed-tools:` as a YAML list: `Read(/${CLAUDE_PLUGIN_ROOT}/**)` plus one `Bash(<interpreter> ${CLAUDE_PLUGIN_ROOT}/<path> *)` per script it calls that is not in `NEVER_PREAPPROVED`. That means: `review_page.py` for the seven page skills; `pr_qa_page.py`, `pr_qa_findings.py`, `pr_qa_plan.py` for pr-qa; `todos_page.py` for todos; `capture.cjs` for visual-qa. Prose that says "paths relative to this skill's folder" for scripts (pr-qa "The helper scripts" paragraph, visual-qa line 46, todos lines 13–15) changes to "run it exactly as written; Claude Code fills in `${CLAUDE_PLUGIN_ROOT}`, and the allow rule only matches the unquoted form." Read paths (`../../reference/...`) are unchanged.

  `reference/review-page.md` is not a skill, so nothing is substituted there: its block becomes `python3 <plugin root>/shared/review_page/review_page.py ...` with one sentence: "Use the absolute plugin root your skill showed you, unquoted, so the allow rule matches. Write the spec with your file tool; do not write a script to generate it, since every new script is one more approval."

  Versions: article-copy-edit 1.4.0→1.5.0, design-review 1.6.2→1.7.0, photo-picker 1.2.1→1.3.0, pr-qa 1.5.1→1.6.0, qa-checklist 1.1.0→1.2.0, questions 1.2.0→1.3.0, style-guide 1.7.0→1.8.0, todos 1.2.0→1.3.0, visual-qa 1.2.0→1.3.0, working-log 1.10.2→1.11.0. Changelog text (same for each, naming that skill's scripts): "Runs its scripts through `${CLAUDE_PLUGIN_ROOT}` and pre-approves them and reads of the plugin's own files, so a session no longer asks permission for each one."

- [ ] **Step 3: Run to verify it passes**

  Run: `python3 bin/check-skills && python3 -m unittest tests.test_check_skills -v`
  Expected: exit 0, all PASS.

- [ ] **Step 4: Commit**

  ```bash
  git add bin/check-skills tests/test_check_skills.py reference/review-page.md \
    skills/{article-copy-edit,design-review,photo-picker,pr-qa,qa-checklist,questions,style-guide,todos,visual-qa,working-log}/SKILL.md \
    skills/{article-copy-edit,design-review,photo-picker,pr-qa,qa-checklist,questions,style-guide,todos,visual-qa,working-log}/CHANGELOG.md
  git commit -m "Skills run plugin scripts through CLAUDE_PLUGIN_ROOT and pre-approve the safe ones"
  ```
  Expected: the hook bumps `.claude-plugin/plugin.json` 1.1.3 → 1.2.0 and stages it.

### Task 4: The README "Allow Proofs" block and its generator

**Files:**
- Create: `shared/allow_block.py`
- Modify: `README.md` (new `## Allow Proofs` section right after the install paragraph at line 29, between `<!-- allow-proofs:start -->` and `<!-- allow-proofs:end -->`)
- Test: `tests/test_allow_block.py`

**Interfaces:**
- Consumes: the `allowed-tools` lists from every `skills/*/SKILL.md` (read at run time; no second list of scripts anywhere).
- Produces: `shared/allow_block.py`
  - `rules(home: str, config_dir: str | None, headless: bool) -> list[str]`: the Read rule first, then one Bash rule per pre-approved script, sorted, each `Bash(<interp> <base>/plugins/cache/proofs/proofs/*/<path> *)` where `<base>` is `config_dir` or `<home>/.claude`. With `headless=True`, one extra rule for `shared/capture/with_server.py`.
  - CLI: `python3 <plugin root>/shared/allow_block.py [--headless]` prints `{"permissions": {"allow": [...]}}` (indent 2). Uses `$CLAUDE_CONFIG_DIR` when set. Prints a stderr warning when the home path contains a space ("Bash rules cannot match a path with spaces; ...").

- [ ] **Step 1: Write the failing tests**

  ```python
  def test_rules_cover_every_preapproved_script(self):
      # set of script paths in rules(...) == union of allowed-tools Bash rules across skills/*/SKILL.md
  def test_read_rule_uses_tilde_by_default(self):
      # rules("/opt/home", None, False)[0] == "Read(~/.claude/plugins/cache/proofs/**)"
  def test_config_dir_makes_an_absolute_read_rule(self):
      # rules("/opt/home", "/opt/cfg", False)[0] == "Read(//opt/cfg/plugins/cache/proofs/**)"
  def test_version_folder_is_a_wildcard(self):
      # every Bash rule contains "/plugins/cache/proofs/proofs/*/"
  def test_rules_match_the_commands_skills_write(self):
      # for each skill invocation with ${CLAUDE_PLUGIN_ROOT} -> "/opt/home/.claude/plugins/cache/proofs/proofs/1.2.0",
      # some rule matches (use check-skills' rule_matches), unless the script is in NEVER_PREAPPROVED
  def test_capture_helper_only_with_headless(self):
      # "with_server.py" absent from rules(..., False), present in rules(..., True)
  def test_readme_block_matches_the_generator(self):
      # JSON between the README markers == rules with home "~" (Bash lines printed with "~"), headless=False
  def test_space_in_home_warns(self):
      # CLI with HOME="/opt/my home" -> stderr contains "spaces"
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_allow_block -v`
  Expected: FAIL (`allow_block` not found).

- [ ] **Step 3: Implement `shared/allow_block.py` and the README section**

  README section, in this order: one sentence on why ("Proofs reads its own reference files and runs its own scripts, which sit outside your project, so Claude Code asks each time; in `claude -p` it simply refuses"); the block (with `~`); "Claude Code fills in `~` in the Read line but not in Bash lines. This prints the block with your home folder filled in:" followed by `python3 "$(ls -d ~/.claude/plugins/cache/proofs/proofs/*/ | sort -V | tail -1)shared/allow_block.py"`; where to paste it (`~/.claude/settings.json` for every project, or `.claude/settings.local.json` for one, never the committed `.claude/settings.json`, since it holds your home path); the `--headless` line with its warning ("this lets Claude start any server command through the helper without asking; add it only for unattended runs"); the five scripts that still ask and why (one line). If Task 1 found Q4 = yes, ship the plain block only and skip the generator and its tests except `test_readme_block_matches...`, rewritten against a constant.

- [ ] **Step 4: Run to verify they pass**

  Run: the local suite (Global Constraints), `PROOFS_PLAYWRIGHT` unset.
  Expected: all PASS, check-skills and privacy-scan exit 0.

- [ ] **Step 5: Manual check that it closes friction #2**

  Rerun Task 1 Step 1 with `--plugin-dir <worktree>` and a `--settings` file holding the generator's output for this worktree (substitute the worktree path for the cache base). Expected: `permission_denials` is 0 for reads under the plugin and for `review_page.py`. Paste the before/after counts into the PR body.

- [ ] **Step 6: Commit, push, open PR A**

  ```bash
  git add shared/allow_block.py tests/test_allow_block.py README.md
  git commit -m "README: Allow Proofs block, printed for this machine by shared/allow_block.py"
  git push origin fix/allow-proofs
  gh pr create --title "Proofs stops asking permission for its own files and scripts" --body-file -
  ```
  PR body: friction line closed (#2), the spike answers, the denial counts, the local suite result.

---

## PR B: `fix/capture-helper` (problems 2, 4, 6; closes friction #1, #4, #5 first sentence, #6)

### Task 5: `shared/capture/with_server.py`, a start-wait-capture-stop helper

**Files:**
- Create: `shared/capture/with_server.py`
- Test: `tests/test_with_server.py`

**Interfaces:**
- Produces: CLI
  ```
  python3 ${CLAUDE_PLUGIN_ROOT}/shared/capture/with_server.py --start "<server command>" --url <url> \
      [--cwd DIR] [--timeout 120] [--grace 5] [--log FILE] [--pidfile FILE] -- <capture command> [args...]
  ```
  - Defaults: `--log .proofs/server.log`, `--pidfile .proofs/server.pid` (both relative to `--cwd`, else the current folder; folders created).
  - Exit codes: the capture command's own code when the server came up; `3` server never answered below 500 within `--timeout`; `4` server exited before answering; `128 + signum` when the helper was stopped by SIGINT, SIGTERM or SIGHUP; argparse's `2` on bad usage.
  - The capture command gets `PROOFS_BASE_URL=<url>` in its environment.
  - stdout lines, exact prefixes: `server: started pid <n>, log <file>`, `server: ready after <s>s (HTTP <code>)`, `server: already answering at <url>; not started by this helper, so it will not be stopped`, `server: stopped`, `server: reaped a leftover server (pid <n>) from an earlier run`. On exits 3 and 4, the last 20 lines of the log go to stderr, and for 3 the last HTTP status seen (`last answer: HTTP 500`).
  - Python functions: `wait_ready(url: str, deadline: float, proc: subprocess.Popen) -> int` (HTTP status, or raises `ServerExited` / `NotReady(last_status)`); `stop(proc: subprocess.Popen, grace: float) -> None`; `main(argv: list[str] | None = None) -> int`.

  Decisions the tests pin: the server runs with `start_new_session=True`, `stdin=DEVNULL`, stdout and stderr to the log file (so nothing holds Claude's Bash pipes open; that is what kept the `-p` turn alive in friction #1). Stopping is `killpg(SIGTERM)`, wait `--grace`, then `killpg(SIGKILL)`, then remove the pidfile; it runs in `finally`, and SIGINT/SIGTERM/SIGHUP handlers raise so `finally` runs (Python's equivalent of a shell `trap`). A daemon thread checks `os.getppid()` once a second and, if the helper has been reparented (Claude or its shell was killed), stops the server and exits 129. On start, an existing pidfile whose process group is alive is killed first (it can only be a server this helper started). Readiness: any HTTP response below 500; connection errors and 5xx mean not ready yet; poll every 0.5 s. POSIX only (macOS and Linux); say so in the docstring.

- [ ] **Step 1: Write the failing tests**

  Fixtures: a free port from `socket.bind(("127.0.0.1", 0))`; a server command `sh -c 'python3 -m http.server $PORT --bind 127.0.0.1 & echo $! > child.pid; echo $$ > parent.pid; wait'` so there is a grandchild to prove the whole group dies; helper `gone(pid)` polls `os.kill(pid, 0)` for up to 3 s and is true on `ProcessLookupError`; `port_closed(port)`.

  ```python
  def test_runs_capture_then_stops_the_whole_server_tree(self):
      # capture: sh -c 'curl -sf "$PROOFS_BASE_URL" > page.html'; exit 0; page.html non-empty;
      # gone(parent) and gone(child); port_closed; stdout has "server: ready" and "server: stopped"
  def test_helper_releases_its_output_pipes(self):
      # subprocess.run([... helper ...], capture_output=True, timeout=30) returns (no TimeoutExpired)
  def test_capture_failure_keeps_its_exit_code_and_stops_server(self):
      # capture: sh -c 'exit 7' -> returncode 7, server tree gone
  def test_signal_to_helper_stops_server(self):
      # for sig in (SIGINT, SIGTERM, SIGHUP): capture "sleep 30"; after "server: ready" send sig;
      # returncode == 128 + sig; server tree gone; pidfile removed
  def test_server_that_ignores_sigterm_is_killed_after_grace(self):
      # server: sh -c 'trap "" TERM; exec python3 -m http.server $PORT --bind 127.0.0.1', --grace 1 -> gone within 3 s
  def test_server_never_ready_exits_3_and_stops(self):
      # server: sleep 100, --timeout 2 -> returncode 3, gone, stderr has log tail
  def test_server_answering_500_is_not_ready(self):
      # server: python3 -c (tiny http.server handler returning 500), --timeout 3 -> returncode 3,
      # stderr contains "last answer: HTTP 500", capture never ran (its marker file absent)
  def test_server_exiting_early_exits_4(self):
      # server: sh -c 'echo boom; exit 1' -> returncode 4, stderr contains "boom"
  def test_already_running_server_is_left_alone(self):
      # start http.server in the test, then run helper with --url on it -> exit 0,
      # stdout contains "not started by this helper"; the test's own server still answers afterwards
  def test_parent_death_stops_server(self):
      # launcher: sh -c 'python3 helper ... -- sleep 60' started by the test; after "server: ready" in the log,
      # SIGKILL the sh; within 5 s the helper and the server tree are gone
  def test_stale_pidfile_is_reaped(self):
      # start a server group by hand with start_new_session, write its pid to the pidfile,
      # run the helper with that --pidfile -> stdout "reaped a leftover server", old pid gone
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_with_server -v`
  Expected: FAIL (helper file missing).

- [ ] **Step 3: Implement `shared/capture/with_server.py`** to the interface above.

- [ ] **Step 4: Run to verify they pass**

  Run: `python3 -m unittest tests.test_with_server -v` (foreground), then `pgrep -f "http.server"`.
  Expected: all PASS; `pgrep` prints nothing started by the tests.

- [ ] **Step 5: Commit**

  ```bash
  git add shared/capture/with_server.py tests/test_with_server.py
  git commit -m "Add with_server.py: start a dev server, capture, always stop it"
  ```

### Task 6: design-review always captures "before" from the running app

**Files:**
- Modify: `skills/design-review/SKILL.md` step 2 (lines 27–45 in #28's version); `version: 1.7.0` → `1.8.0`; `skills/design-review/CHANGELOG.md`
- Test: `tests/test_skill_guidance.py` (new)

**Interfaces:**
- Consumes: Task 5's CLI; Task 3's invocation form.
- Produces: `tests/test_skill_guidance.py` with a helper `section(skill: str, heading: str) -> str` (text under a `##`/`###` heading of `skills/<skill>/SKILL.md`), reused by Task 7.

- [ ] **Step 1: Write the failing tests**

  ```python
  def test_design_review_captures_through_the_helper(self):
      # step 2 text contains "${CLAUDE_PLUGIN_ROOT}/shared/capture/with_server.py --start"
  def test_design_review_forbids_background_servers(self):
      # step 2 text contains "run_in_background" and "claude -p"
  def test_committed_screenshots_must_be_labeled_with_date(self):
      # step 2 text contains "committed screenshot" and "git log -1 --format=%cs"
  def test_every_chrome_line_turns_off_code_sign_clone(self):
      # in every skills/*/SKILL.md and reference/*.md, join backslash-continued lines into one command first
      # (pr-qa's setup-browser example spans two lines), then every command containing "--headless"
      # also contains "--disable-features=MacAppCodeSignClone"
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_skill_guidance -v`
  Expected: the first three FAIL; the Chrome test PASSES already (it guards #28's work).

- [ ] **Step 3: Rewrite step 2**

  Decisions: the "before" is always a capture of the running app. If dependencies are missing (no `node_modules`, no bundle), install them with the project's own install command; do not fall back to images in the repo. Start, wait, capture and stop in one call to the helper, with the Chrome line carrying the flag, for example:
  ```bash
  python3 ${CLAUDE_PLUGIN_ROOT}/shared/capture/with_server.py --start "npm run dev -- -p 3311" \
    --url http://localhost:3311/ -- sh -c '"$CHROME" --headless --disable-features=MacAppCodeSignClone \
    --hide-scrollbars --window-size=390,2200 --screenshot=before-390.png "$PROOFS_BASE_URL"'
  ```
  Never start the server with `run_in_background` or `&`: in `claude -p` the turn then never ends, and when it is stopped the server dies with it. A headless 390 px capture works (verified in the Next.js run); do not claim otherwise. Committed screenshots may be used only when the project has no way to run, and then each item says so in its Reason: "committed screenshot, last changed YYYY-MM-DD" from `git log -1 --format=%cs -- <file>`. Remove the old free-standing `for i in $(seq 1 20)` poll loop (the helper replaces it). Changelog: "The 'before' is always captured from the running app through the new start-capture-stop helper, which works in `claude -p` and leaves no server running. A committed screenshot is used only when the app cannot run, labeled with its date."

- [ ] **Step 4: Run to verify they pass**

  Run: `python3 -m unittest tests.test_skill_guidance -v && python3 bin/check-skills`
  Expected: all PASS (check-skills sees `with_server.py` uncovered but in `NEVER_PREAPPROVED`).

- [ ] **Step 5: Commit**

  ```bash
  git add skills/design-review/SKILL.md skills/design-review/CHANGELOG.md tests/test_skill_guidance.py
  git commit -m "design-review: capture the running app through with_server.py"
  ```

### Task 7: pr-qa uses the helper and keeps its base worktree under `.proofs/`

**Files:**
- Modify: `skills/pr-qa/SKILL.md` ("The Sequence" steps 2–3, "The four things that ruin a screenshot run" bullet 2 at lines 297–300, "Common Mistakes" cleanup bullet); `version: 1.6.0` → `1.7.0`; `skills/pr-qa/CHANGELOG.md`
- Test: `tests/test_skill_guidance.py`

**Interfaces:**
- Consumes: Task 5's CLI (`--cwd` for the worktree); Task 6's `section()` helper.

- [ ] **Step 1: Write the failing tests**

  ```python
  def test_pr_qa_base_worktree_lives_under_dot_proofs(self):
      # SKILL.md contains "git worktree add .proofs/base" and "info/exclude"
  def test_pr_qa_installs_dependencies_instead_of_symlinking(self):
      # contains "npm ci"; the "four things" section no longer says to link node_modules
      # (assert "Link or copy them in" absent and "do not symlink `node_modules`" present)
  def test_pr_qa_captures_through_the_helper_with_cwd(self):
      # contains "with_server.py --cwd .proofs/base"
  def test_pr_qa_cleanup_removes_the_base_worktree(self):
      # contains "git worktree remove .proofs/base"
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_skill_guidance -v`
  Expected: the four new tests FAIL.

- [ ] **Step 3: Rewrite the sections**

  Decisions: the before-branch checkout is `git worktree add .proofs/base origin/<base>` inside the repo, never outside it. If `.proofs/` is not already ignored (`git check-ignore -q .proofs/`), add it to `$(git rev-parse --git-path info/exclude)`, which changes nothing that gets committed. Copy untracked settings (`.env`) in; install dependencies there with the project's own install (`npm ci`, `bundle install`, ...), and do not symlink `node_modules`: Next.js with Turbopack returned HTTP 500 through a symlinked one. Before and after shots each run through the helper (`--cwd .proofs/base` for before, the PR checkout for after), on different high ports. Cleanup: `git worktree remove .proofs/base`. Changelog: "Before shots come from a worktree at `.proofs/base`, with its own installed dependencies, and every capture runs through the start-capture-stop helper."

- [ ] **Step 4: Run the local suite**

  Run: the local suite, `PROOFS_PLAYWRIGHT` unset.
  Expected: all PASS.

- [ ] **Step 5: Manual check that it closes friction #1**

  In a scratch Next.js app (any `npx create-next-app` folder with `node_modules` installed), run one `claude -p --plugin-dir <worktree> --output-format json` turn asking for a design review of `/` in file mode. Expected: the `claude` process exits by itself after its `result` event (time it; it must not sit for minutes), and `lsof -ti:<port>` prints nothing afterwards. Paste both into the PR body.

- [ ] **Step 6: Commit, push, open PR B**

  ```bash
  git add skills/pr-qa/SKILL.md skills/pr-qa/CHANGELOG.md tests/test_skill_guidance.py
  git commit -m "pr-qa: base worktree under .proofs/, installed dependencies, captures through with_server.py"
  git push origin fix/capture-helper
  gh pr create --title "Screenshots start and stop their own server, in one step" --body-file -
  ```

---

## PR C: `fix/builder-smoke-spelling` (problems 3 and 9; closes friction #3, #11)

### Task 8: `--smoke` runs on the installed Google Chrome

**Files:**
- Create: `shared/review_page/launch.cjs`
- Modify: `shared/review_page/smoke.cjs:13` (launch through `launch.cjs`); `shared/review_page/review_page.py` (`find_playwright`, `smoke`'s not-found message); `reference/review-page.md` (the `--smoke` paragraph at lines 204–212)
- Test: `tests/test_review_page.py` (new class `BrowserLaunch`, node only, no Playwright needed)

**Interfaces:**
- Produces:
  - `launch.cjs` exports `async function launchChromium(chromium, env) -> Browser` and `const CHROME_ARGS = ["--disable-features=MacAppCodeSignClone"]`. Order: if `env.PROOFS_BROWSER_CHANNEL` is set, one launch with that channel. Otherwise the bundled browser; if that throws a message containing `Executable doesn't exist`, retry with `channel: "chrome"`. Every launch passes `args: CHROME_ARGS`. If the last attempt fails, throw an Error whose message includes both failures and `HOW_TO`.
  - `HOW_TO` (exact, also used by `review_page.py`): `Install Google Chrome, or point PROOFS_BROWSER_CHANNEL at another installed channel. No browser download is needed: PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --prefix ~/.cache/proofs-playwright playwright@1.61.1`
  - `find_playwright(arg)` also looks at `~/.cache/proofs-playwright/node_modules/playwright` after `PROOFS_PLAYWRIGHT` and before the cwd lookup.
  - `smoke()`'s not-found error becomes `"Playwright not found. " + HOW_TO_PY` where `HOW_TO_PY` holds the same text as `HOW_TO`.

- [ ] **Step 1: Write the failing tests** (a node driver requires `launch.cjs` and passes a fake `chromium` whose `launch(opts)` records `opts` and throws on a script)

  ```python
  def test_launch_uses_bundled_browser_first_with_the_flag(self):
      # fake succeeds -> one call, opts.args == ["--disable-features=MacAppCodeSignClone"], no channel
  def test_launch_falls_back_to_installed_chrome(self):
      # first call throws "Executable doesn't exist at /x" -> second call has channel "chrome" and the flag
  def test_channel_env_forces_one_launch(self):
      # env PROOFS_BROWSER_CHANNEL=chrome -> one call with channel "chrome"
  def test_other_launch_errors_are_not_retried(self):
      # first call throws "spawn EACCES" -> rejects, one call only
  def test_launch_reports_how_to_get_a_browser_when_both_fail(self):  # Review Focus 4
      # both throw -> message contains "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1" and "Install Google Chrome"
  def test_find_playwright_checks_the_proofs_cache(self):
      # HOME=tmp with tmp/.cache/proofs-playwright/node_modules/playwright/package.json -> that path
  def test_smoke_without_playwright_says_how_to_get_it(self):
      # HOME=empty tmp, PROOFS_PLAYWRIGHT unset, cwd=tmp -> smoke() returns (None, {"error": ...}) containing
      # "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1"
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_review_page.BrowserLaunch -v`
  Expected: FAIL (`launch.cjs` missing).

- [ ] **Step 3: Implement** `launch.cjs`, wire it into `smoke.cjs` (replace `chromium.launch()`), extend `find_playwright` and the message. In `reference/review-page.md`, replace "Without Playwright, open the page..." with: the one-line install (`HOW_TO`'s command), that it uses the installed Google Chrome and downloads no browser, and "a headless 390 px viewport renders correctly; the smoke check measures sideways scroll at 390 itself."

- [ ] **Step 4: Run to verify they pass, then the real click-through on Chrome**

  Run: `python3 -m unittest tests.test_review_page.BrowserLaunch -v`, then with the Global Constraints install and `PROOFS_PLAYWRIGHT` set: `python3 -m unittest tests.test_review_page.ClickThrough -v`, then `find /private/var/folders -maxdepth 4 -name 'com.google.Chrome.code_sign_clone*' 2>/dev/null`.
  Expected: all PASS, using Google Chrome (no Chromium was downloaded: `ls ~/Library/Caches/ms-playwright` shows nothing new); the `find` prints nothing new. If `ClickThrough` finds a sideways scroll at 390 on the design-review example, that is friction #3's unverified clipping (screens/03) made real: report it in the PR body and fix it in `shared/review_page/style.css` in this task.

- [ ] **Step 5: Commit**

  ```bash
  git add shared/review_page/launch.cjs shared/review_page/smoke.cjs shared/review_page/review_page.py \
    reference/review-page.md tests/test_review_page.py
  git commit -m "--smoke falls back to installed Google Chrome; no browser download"
  ```

### Task 9: The builder warns on British spellings in reader-visible text

**Files:**
- Modify: `shared/review_page/review_page.py` (`warnings(path)` at line 1057; new `BRITISH` table and `spelling_warnings`); `reference/review-page.md` (one line under the build checks)
- Test: `tests/test_review_page.py` (class `Spelling`); `tests/test_spelling.py` (new)

**Interfaces:**
- Produces:
  - `BRITISH: dict[str, str]`, regex (word-bounded, case-insensitive) → American form. Exactly these: `behaviour(s)`, `colour(s|ed|ing|ful)`, `favour(s|ed|ing|ite|ites)`, `honour(s|ed|ing)`, `labour`, `neighbour(s|hood)`, `flavour(s)`, `labell(ed|ing)`, `modell(ed|ing)`, `travell(ed|ing|er)`, `grey(s|er|ish)?`, `centre(s|d)?`, `metre(s)`, `litre(s)`, `fibre(s)`, `theatre(s)`, `defence(s)`, `catalogue(s|d)?`, `analys(e|ed|ing)` (not `analyses`), and `-is(e|es|ed|ing|ation|ations)` on the stems `organ`, `recogn`, `real`, `priorit`, `summar`, `normal`, `anonym`, `custom`, `optim`, `minim`, `maxim`, `standard`, `categor`, `emphas`. Values are the American spelling of the stem (for example `behavior`, `organize`).
  - `spelling_warnings(spec: dict) -> list[str]`: one line per distinct word found, `british spelling "behaviour" (American: "behavior") in <where>`, where `<where>` is the item id or section title. Scans only reader-visible strings: titles, headers, `*_html` fields with tags stripped, notes, options, reasons. It skips `css`, `assets`, every `href`/`src` value and anything inside `<style>` or `<code>`.
  - **Off by default (Ben, 2026-11-21).** On only when the environment has `PROOFS_SPELLING=american`; any other value or unset → no spelling warnings. Proofs' own shipped text is checked by `tests/test_spelling.py` regardless.
  - `warnings(path)` reads the spec from the page's `rp-spec` script and appends `spelling_warnings`; warnings never fail the build.

- [ ] **Step 1: Write the failing tests**

  ```python
  # tests/test_review_page.py, class Spelling
  def test_british_word_in_an_entry_warns(self):
      # build log.json with one entry body "the old behaviour" -> warnings(page) has
      # 'british spelling "behaviour" (American: "behavior")'; build exit code still 0
  def test_spelling_ignores_css_urls_and_assets(self):  # Review Focus 5
      # css ".grey-card{}", a link href="/colour-guide", an asset named "centre.png" -> no spelling warning
  def test_analyses_is_not_flagged(self):
      # text "two analyses" -> no warning
  def test_spelling_is_off_by_default(self):
      # PROOFS_SPELLING unset with "behaviour" -> no spelling warning
  def test_spelling_opt_in(self):
      # PROOFS_SPELLING=american with "behaviour" -> warning (the other Spelling tests set it too)
  def test_examples_have_no_british_spelling(self):
      # every shared/review_page/examples/*.json builds with no spelling warning

  # tests/test_spelling.py
  def test_shipped_text_is_american(self):
      # every file under skills/, shared/, reference/ plus README.md and evals/README.md,
      # text files only, has no BRITISH match (word-bounded); review_page.py's BRITISH table lines are skipped
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest tests.test_review_page.Spelling tests.test_spelling -v`
  Expected: the `Spelling` tests FAIL (no warning emitted, `BRITISH` missing); `test_shipped_text_is_american` fails on import of `BRITISH`.

- [ ] **Step 3: Implement** the table, `spelling_warnings` and the `warnings` hook. Add one line to `reference/review-page.md`: "It also warns about British spellings in what the reader sees (`behaviour` → `behavior`); it is off unless the project sets `PROOFS_SPELLING=american`."

- [ ] **Step 4: Run the local suite** (now with `PROOFS_PLAYWRIGHT` set; Task 8 made click-through work on Chrome)

  Expected: all PASS.

- [ ] **Step 5: Commit, push, open PR C**

  ```bash
  git add shared/review_page/review_page.py reference/review-page.md tests/test_review_page.py tests/test_spelling.py
  git commit -m "Page builder warns on British spellings in reader-visible text"
  git push origin fix/builder-smoke-spelling
  gh pr create --title "Page self-checks run on installed Chrome; builder flags British spellings" --body-file -
  ```
  Expected on the first commit of the branch: the hook bumps the plugin by a patch (shared files only).

---

## PR D: `fix/findings-not-measured` (problem 5, closes friction #12)

### Task 10: No measurements means "not measured", never "clean"

**Files:**
- Modify: `skills/pr-qa/scripts/pr_qa_findings.py` (`summarize`, `main`, docstring); `skills/pr-qa/scripts/pr_qa_page.py` (`load_evidence` lines 46–65, `effective_verdict` lines 68–85, the evidence section render); `skills/pr-qa/SKILL.md` (the `pr_qa_findings.py` paragraph at lines 130–134); `version: 1.7.0` → `1.7.1`; `skills/pr-qa/CHANGELOG.md`
- Test: `skills/pr-qa/tests/test_pr_qa_findings.py`, `skills/pr-qa/tests/test_pr_qa_page.py`

**Interfaces:**
- Produces:
  - `MEASURES = ("overflow", "scrollWidth", "clientWidth", "smallTargets", "errors")`.
  - `measured(before: list, after: list) -> bool`: true only when `before` and `after` each hold at least one shot carrying any `MEASURES` key.
  - `summarize(findings, plan=None, measured=True) -> dict`: verdict is `hold` when there is any blocker (measured or not); otherwise, when `measured` is false, `"unknown"` with `"measured": false` and `"note": "not measured: before.json and after.json hold no layout measurements, so no regression could be checked"`; otherwise `look`/`clean` as today with `"measured": true`.
  - `load_evidence` carries `measured` (default `True` for older findings files) and `note`.
  - `effective_verdict`: when the evidence verdict is `unknown` because `measured` is false, a human warning makes it `look` (a reviewer did look); with no human findings it stays `unknown`. Every other rule is unchanged.
  - The page shows `note` as one line ("Machine check: not measured ...") in that PR's findings area.

- [ ] **Step 1: Write the failing tests**

  ```python
  # test_pr_qa_findings.py, class NotMeasuredTest
  def test_no_shots_is_not_measured(self):
      # summarize(compare([], []), measured=measured([], []))["verdict"] == "unknown"; ["measured"] is False
  def test_shots_without_measurements_are_not_measured(self):
      # before/after shots with only label/size/slug/path/file -> verdict "unknown", "not measured" in note
  def test_only_after_measured_is_not_measured(self):
      # measured([bare shot], [shot(overflow=0)]) is False
  def test_a_redirect_blocker_still_holds_when_unmeasured(self):
      # after = [bare shot with redirected=True] -> verdict "hold"
  def test_measured_clean_is_still_clean(self):
      # existing shot() helpers -> verdict "clean", measured True
  def test_cli_writes_not_measured_for_an_empty_folder(self):
      # main(["--dir", empty tmp]) stdout JSON verdict "unknown"

  # test_pr_qa_page.py
  def test_unmeasured_evidence_with_a_human_warning_reads_look_first(self):
      # effective_verdict({"present": True, "verdict": "unknown", "measured": False}, [{"severity": "warning"}]) == "look"
  def test_unmeasured_evidence_without_human_findings_stays_unknown(self):
      # same evidence, [] -> "unknown"
  def test_old_findings_files_count_as_measured(self):
      # load_evidence on a findings.json with no "measured" key -> evidence["measured"] is True
  def test_not_measured_note_is_on_the_page(self):
      # rendered page for that evidence contains "not measured"
  ```

- [ ] **Step 2: Run to verify they fail**

  Run: `python3 -m unittest discover skills/pr-qa/tests -v`
  Expected: the new tests FAIL; existing ones pass.

- [ ] **Step 3: Implement** to the interface. In SKILL.md, after the `pr_qa_findings.py` paragraph: "With no layout measurements in `before.json` and `after.json` (`overflow`, `scrollWidth`, `smallTargets`, `errors`), the verdict is `unknown`, 'not measured', never `clean`. Save its output with `> <dir>/findings.json`." Changelog: "`pr_qa_findings.py` says 'not measured' instead of 'clean' when the evidence holds no measurements."

- [ ] **Step 4: Run the local suite**

  Expected: all PASS.

- [ ] **Step 5: Commit, push, open PR D**

  ```bash
  git add skills/pr-qa/scripts/pr_qa_findings.py skills/pr-qa/scripts/pr_qa_page.py \
    skills/pr-qa/tests/test_pr_qa_findings.py skills/pr-qa/tests/test_pr_qa_page.py \
    skills/pr-qa/SKILL.md skills/pr-qa/CHANGELOG.md
  git commit -m "pr-qa findings: no measurements means not measured, never clean"
  git push origin fix/findings-not-measured
  gh pr create --title "pr-qa says 'not measured' instead of 'clean' when nothing was measured" --body-file -
  ```

---

## For the Next.js rerun

After all four merge and the plugin updates, the rerun checks: (#2) `permission_denials` for plugin reads and pre-approved scripts is 0 with the Allow block; (#1) no `-p` turn outlives its result and no server is left on the port; (#4) design-review's "before" images come from the running app, or are labeled committed with a date; (#5, #6) pr-qa's base worktree is `.proofs/base` with installed dependencies; (#3) `--smoke` ran on all pages; (#11) the builder printed no spelling warning, or the session fixed what it printed; (#12) `findings.json` says `unknown`/"not measured" when no measurements were recorded.

Follow-up noticed while planning, not in scope: `skills/visual-qa/scripts/capture.cjs:200` also calls `chromium.launch()` with no Chrome fallback and no `MacAppCodeSignClone` flag; it could reuse `launch.cjs` in a later PR.
