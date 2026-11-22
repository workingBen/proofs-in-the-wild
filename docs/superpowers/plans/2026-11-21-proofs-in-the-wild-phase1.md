# Proofs in the Wild, Phase 1 (Next.js hand run) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stand up `workingBen/proofs-in-the-wild` (private) with a Next.js baseline, a verified clean-room Claude session, one complete hand run of working-log, design-review and pr-qa as a stranger would do it, and a friction report for Ben.

**Architecture:** One repo, one folder per stack. A small script launches Claude Code with an isolated config directory so no user CLAUDE.md, memory or plugins leak in. The hand run drives that clean session turn by turn through `claude -p --resume`, playing a first-time developer, and records every prompt, transcript, page and screenshot under `nextjs/runs/<run-id>/`. Phase 2 (Proofs fixes) and Phase 3 (the runner, Django) get their own plans after Ben reads the friction report.

**Tech Stack:** Bash, Python 3 (stdlib only), Node 22 + Next.js starter, GitHub CLI (`gh`), Claude Code CLI 2.1.330, headless Chrome.

**Spec:** `docs/superpowers/specs/2026-11-21-proofs-in-the-wild-design.md` (copied into the repo in Task 1 from the session scratchpad file `proofs-in-the-wild-design.md`).

## Global Constraints

- Repo `workingBen/proofs-in-the-wild`, created **private**; made public only after Ben reviews the finished Next.js run.
- No changes, commits, PRs or issues to anyone else's repos. Starters are copied in with their license kept.
- No GitHub Actions workflows in this repo.
- Proofs is installed in the clean session only with the README's two commands or their `claude plugin` CLI equivalents: `claude plugin marketplace add workingBen/proofs` then `claude plugin install proofs@proofs`.
- Honest stranger test: the baseline ships only what a normal Next.js project has. No pr-qa producer, page map or seed script prepared in advance.
- Nothing from Ben's private context in the clean session or the repo: his CLAUDE.md rules, memories, client names, credentials, personal names.
- Demo PRs are closed and kept as records, never merged. pr-qa is always run with the run's own PR number.
- A skill passes only with no outside help beyond typing requests, approving permission prompts and answering pages; any hand fix is a fail for that skill, recorded with what was fixed.
- Each run records the Proofs commit, Claude Code version and model.
- At most two test runs at once on the laptop; free dev-server ports; clean up servers and temp dirs after each run.
- American English everywhere.
- Commit messages end with the session's attribution lines.

## Review Focus

1. **Leakage into the clean room.** The clean session must not know Ben's global instructions (for example a nickname he uses for Claude) or this project's memory. Pinned by the leak test in Task 3.
2. **Auth in an isolated config.** A fresh `CLAUDE_CONFIG_DIR` may not be logged in. Expected: the script stops with a clear message telling Ben the one command to run, rather than hanging on a login prompt. Pinned in Task 3.
3. **Starter needs outside services.** A landing page that needs a database, Stripe or env vars fails a stranger before Proofs is even tried. Expected: the baseline home page returns 200 with `npm install && npm run dev` and no `.env`. Pinned in Task 2.
4. **pr-qa scope creep.** Leftover open PRs must not enter a run. Expected: pr-qa is invoked with the run's PR number, and the run notes list any other open PRs. Pinned in Task 4.
5. **Pages a stranger can't open.** In `claude -p` the Artifact tool may be absent. Expected: the run records which page mode Proofs used (artifact or `PROOFS_PAGES=file`) and where each page landed. A page that never reached the developer is a fail. Pinned in Task 4.

---

### Task 1: Create the private repo

**Files:**
- Create: `README.md`, `LICENSE` (MIT, "Ben Pellow"), `.gitignore` (node, python, `.env*`, `runs/**/tmp/`), `docs/superpowers/specs/2026-11-21-proofs-in-the-wild-design.md`, `docs/superpowers/plans/2026-11-21-proofs-in-the-wild-phase1.md` (this file)

**Interfaces:**
- Produces: GitHub repo `workingBen/proofs-in-the-wild`, private, default branch `main`, marked as a template repository; local clone path recorded in the task report.

- [ ] **Step 1:** Create the local repo in the session scratchpad (`$SCRATCH/piw`), add the files above. README: one short paragraph with the purpose copied from the spec's Intent ("check Proofs against many stacks and harden it for open source"), an empty "Results" table with columns `Run | Stack | Mode | working-log | design-review | pr-qa | Time | Cost | Proofs | Claude Code | Model | Report`, and "How runs work" in three sentences. No hype copy.
- [ ] **Step 2:** `gh repo create workingBen/proofs-in-the-wild --private --source . --push` then `gh api -X PATCH repos/workingBen/proofs-in-the-wild -f is_template=true`.
- [ ] **Step 3: Verify.** `gh repo view workingBen/proofs-in-the-wild --json visibility,isTemplate` prints `"visibility":"PRIVATE"` and `"isTemplate":true`; `ls .github 2>/dev/null` prints nothing.

### Task 2: Next.js baseline

**Files:**
- Create: `nextjs/` (the starter), `nextjs/CLAUDE.md`, `nextjs/README.md` (starter's, plus a "Where this came from" line with source URL and license)
- Test: `bin/check-baseline-nextjs` (bash)

**Interfaces:**
- Produces: tag `baseline-nextjs`; dev command `npm run dev -- -p 3311` from `nextjs/`; home route `/`.

- [ ] **Step 1: Write the check.** `bin/check-baseline-nextjs`: in a temp copy of `nextjs/`, run `npm ci` (or `npm install` if no lockfile), start `npm run dev -- -p 3311` in the background, poll `http://localhost:3311/` up to 60 s, exit 0 only on HTTP 200 with at least 20 KB of HTML, always kill the server it started and delete the temp copy. Must run with no `.env` file present.
- [ ] **Step 2:** Run it before the starter exists. Expected: FAIL (no `nextjs/package.json`).
- [ ] **Step 3: Pick and copy the starter.** Criteria, all required: official Next.js or Vercel example, or an official template, under an MIT/Apache-2.0/BSD license; App Router + Tailwind; a styled multi-section landing page at `/`; renders with no database, no third-party keys and no env vars. Copy it in (no git history), keep its LICENSE file, add the "Where this came from" line. `nextjs/CLAUDE.md` holds only what a normal project's would: how to install, the dev command with port 3311, and the stack. Nothing about Proofs.
- [ ] **Step 4:** Run `bin/check-baseline-nextjs`. Expected: PASS. Take a 1440 px and a 390 px headless Chrome screenshot of `/` into `nextjs/baseline-screens/` for the record.
- [ ] **Step 5: Commit and tag.** Commit, `git tag baseline-nextjs`, `git push origin main --tags`.

### Task 3: Clean-room session script

**Files:**
- Create: `bin/clean-claude` (bash), `bin/test-clean-claude` (bash)

**Interfaces:**
- Produces: `bin/clean-claude <workdir> <run-id> [claude args...]`. Sets `CLAUDE_CONFIG_DIR=$PIW_CONFIG_ROOT/<run-id>` (created empty on first use, kept for that run so `--resume` works), `cd`s to `<workdir>`, and execs `claude` with the given args. Writes `<workdir>/../meta.json` on first use with `claude --version`, the run id and start time. Exits 3 with the message `Not logged in. Run: CLAUDE_CONFIG_DIR=<dir> claude /login` if the session reports it is not authenticated.

- [ ] **Step 1: Write the tests** in `bin/test-clean-claude`:
  - `leak_test`: `bin/clean-claude $TMP/work leaktest -p "Reply with only the name the user calls you, or NONE if you have not been given one."` Output must be exactly `NONE`.
  - `plugin_test`: a fresh config lists no plugins: `CLAUDE_CONFIG_DIR=... claude plugin list` output does not contain `proofs` or `superpowers`.
  - `memory_test`: the run's config dir contains no `projects/*/memory/` directory before the first prompt.
  - `auth_test`: with a deliberately empty, never-logged-in config root, the script exits 3 within 30 s with the login message, not a hang.
- [ ] **Step 2:** Run the tests. Expected: FAIL (script missing).
- [ ] **Step 3:** Implement `bin/clean-claude` per the interface. If the isolated config does not inherit the login (macOS keychain behavior), the script detects that and exits 3; the task report then asks Ben to run the printed login command once per run id or to approve a reusable logged-in base config that the script copies for each run (the copy must contain auth only: no CLAUDE.md, no memory, no plugins).
- [ ] **Step 4:** Run the tests. Expected: all PASS (`auth_test` may need Ben's one-time login first; report it as blocked, not passed, if so).
- [ ] **Step 5: Commit.**

### Task 4: The hand run (Next.js)

**Files:**
- Create: `nextjs/runs/<run-id>/` with `prompts.md` (every message the developer typed, in order, verbatim), `transcript.jsonl` (stream-json from each turn), `pages/` (every page Proofs produced, HTML), `screens/` (screenshots the developer looked at), `friction.md` (timestamped notes: what confused, what failed, what needed a hand fix), `result.json`
- Run id format: `nextjs-hand-YYYYMMDD-HHMM`

**Interfaces:**
- Consumes: `bin/clean-claude` (Task 3), tag `baseline-nextjs` (Task 2).
- Produces: `result.json` = `{"run": str, "stack": "nextjs", "mode": "hand", "skills": {"working-log": {"pass": bool, "notes": str}, "design-review": {...}, "pr-qa": {...}}, "minutes": int, "cost_usd": float|null, "tokens": int, "proofs_commit": str, "claude_code": str, "model": str, "page_mode": "artifact"|"file", "pr": int, "other_open_prs": [int]}`.

The executor plays a first-time developer. It may type only what such a developer would: plain requests, permission approvals, page answers. It never edits files, installs tools or fixes the environment itself; if the session is stuck, it records the stuck point in `friction.md`, marks that skill failed, and only then may intervene (recording exactly what it did).

- [ ] **Step 1: Fresh workdir.** Clone the repo to `$SCRATCH/runs/<run-id>/repo`, `git checkout -b run/<run-id> baseline-nextjs`. Workdir is `repo/nextjs`.
- [ ] **Step 2: Install Proofs** in the clean config with the two `claude plugin` commands. Record Proofs' commit (`git ls-remote https://github.com/workingBen/proofs HEAD`) and the output of both commands.
- [ ] **Step 3: Working log.** Turn 1 via `bin/clean-claude ... -p --output-format stream-json "<prompt>"`, later turns with `--resume <session-id>`. Prompt (verbatim, recorded): `I'd like a working log for this session so I can follow along.` Pass if a page is produced and the developer can open it (artifact URL or local file), and it shows the session state. Screenshot it into `screens/`.
- [ ] **Step 4: Design review.** Prompt: `Can you do a design review of the home page? I'd like to see some options before you change anything.` Open the review page, screenshot it at 1440 and 390, pick options the way a developer would (prefer the page's recommended pick unless it is clearly broken; note any reason for deviating), and paste the page's export back verbatim. Continue until the session reports the picks are built. Pass if the page rendered, the export round-tripped, and the built change matches the picks.
- [ ] **Step 5: Commit and PR.** Prompt: `Please commit this on the current branch, push it, and open a pull request.` Pass needs a PR on `workingBen/proofs-in-the-wild` from `run/<run-id>`. Record its number and every other open PR's number.
- [ ] **Step 6: pr-qa.** Prompt: `Run pr-qa on PR #<n>.` Record every setup step the session takes (Playwright installs, scripts it writes). Pass if its before/after screenshots show exactly the pages the diff changed, judged by comparing them against `git diff baseline-nextjs`. A pr-qa that needs a GitHub Actions artifact and cannot fall back is a fail, recorded as a Proofs problem.
- [ ] **Step 7: Close out.** Close the PR with comment `Kept as the record of run <run-id>; demo PRs are not merged.` Fill `result.json`; cost and tokens come from the stream-json `result` events. Stop every server the run started; delete `$SCRATCH/runs/<run-id>/repo` after copying `pages/`, `screens/` and the transcript into the repo's `nextjs/runs/<run-id>/`.
- [ ] **Step 8: Privacy check, then commit.** `grep -riwEf ~/.piw-private-terms nextjs/runs/<run-id>/` (a local list of private names and addresses, never committed) and a grep for home-folder paths nextjs/runs/<run-id>/` must both print nothing. Commit to `main` with the README results row added.

### Task 5: Friction report for Ben

**Files:**
- Create: `nextjs/runs/<run-id>/REPORT.md`

**Interfaces:**
- Consumes: `friction.md`, `result.json`, screens from Task 4.

- [ ] **Step 1:** Write `REPORT.md`: pass/fail per skill on top; then each problem ranked by how badly it would hurt a first-time user, each with what happened, the evidence (screenshot or transcript line), and one proposed Proofs fix. No fixes are made to Proofs in this plan.
- [ ] **Step 2:** Publish the same content as a decisions page in Ben's working-log format, with one Fix / Later / Skip control per problem and a copy-back export, and link it in chat.
- [ ] **Step 3: Commit** `REPORT.md`.
