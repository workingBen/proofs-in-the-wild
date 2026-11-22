# Proofs in the wild: design

Date: 2026-11-21 (PT). Owner: Ben Pellow. Status: approved by Ben 2026-11-21.

## Intent

Proofs (github.com/workingBen/proofs) is a Claude Code plugin of 12 skills. So far only Ben has used it, on his own Rails app, in his own setup. Before submitting it to public lists (awesome-claude-code, the awesome-claude-skills lists, Anthropic's plugin directory), Ben wants proof that it works for a developer who is not him, on stacks that are not his.

The purpose is to check Proofs against many stacks and harden it for open source. The work is kept as a public repo: evidence anyone can check, a test anyone can rerun on a new stack, and an honest record of what broke and how it was fixed.

## Success

Ben's definition: for each simulated developer, starting from a small demo app, the developer installs Proofs, asks for a working log and a design review of the app's main page, works the review to completion, commits the chosen changes on a branch, opens a PR, and runs pr-qa, whose before/after screenshots accurately show the change. Working-log, design-review and pr-qa all succeed.

- Developer 2: Next.js (App Router) with Tailwind.
- Developer 3: Django.
(Developer 1 is Ben, on Rails.)

## Goals

1. Find what a stranger trips on in working-log, design-review and pr-qa before Proofs goes public, and fix it in Proofs.
2. A public repo, `workingBen/proofs-in-the-wild`, built to grow to more stacks, that shows each run with real PRs, real commits, before/after screenshots, the exact prompts the developer typed, and a results table.
3. A runner anyone can rerun with one command that reproduces a run and updates the results table: pass/fail per skill, wall time, cost/tokens, and notes on what broke.

## Non-goals

- No changes, commits, PRs or issues to anyone else's repos. Demo apps are copied in from official starters (license kept), never forked-and-pushed back.
- The other 9 Proofs skills are not tested here.
- No GitHub Actions in this work. Actions minutes are a paid budget shared with Ben's other repos; the runner runs locally.
- No submissions to the awesome lists in this work. That comes after, as Track B.

## Anti-goals (would make this a failure even if it technically works)

- Staged or hand-polished results presented as if they were raw. Every screenshot and transcript must come from an actual run. Where a "developer" was a script, the repo says so plainly.
- Hiding failures. Problems found go in the repo with links to the Proofs fixes.
- Hype copy. The README reads like an engineering report.
- Leaking Ben's private context (his CLAUDE.md rules, memories, client names, credentials) into the clean runs or the public repo.

## Approaches considered

- **A. Hand-run and write it up.** Fastest and true to the dogfood goal, but nobody can rerun it.
- **B. Build the runner first.** Most thorough, but it automates a flow nobody has completed once, so it would encode guesses.
- **C. A first, then B.** Picked by Ben. Run Next.js by hand to find friction, fix Proofs, then encode the proven steps as the runner and use it for Django, keeping both the hand run and the scripted runs in the repo.

## Decided

- Approach C.
- One repo, `proofs-in-the-wild`, with one folder per stack (`nextjs/`, `django/`), so new stacks are added as folders, not new repos.
- Public, because a working, rerunnable example is the strongest evidence that Proofs works beyond Ben's own setup, and other people can add stacks to it. It is built private and made public only after Ben reviews it (Claude's call; see below).
- Stacks: Next.js + Tailwind, then Django.
- Demo apps start from an official starter with a real styled landing page, so design-review has something to work on. A bare hello-world page does not qualify.
- Proofs is installed in each clean run only with the two commands in its README (`/plugin marketplace add workingBen/proofs`, `/plugin install proofs@proofs`, or their `claude plugin` CLI equivalents in the scripted runs).
- PRs are opened in `proofs-in-the-wild` itself, because pr-qa reads open pull requests from GitHub.

## How a run works

1. **Clean room.** A fresh Claude Code session with an isolated config: no user CLAUDE.md, no memory, no other plugins, no Ben-specific settings. Working directory is a fresh clone of `proofs-in-the-wild` on a new branch. The stack's own setup (npm install / pip install, dev server command) is documented in that stack folder's own README and CLAUDE.md, the way a normal project would have it.
2. **Install Proofs** with the README's two commands.
3. **Working log.** The developer asks for a working log in plain words (exact prompt recorded).
4. **Design review.** The developer asks for a design review of the main page. The page is built; the developer reads it (screenshots), picks options, and pastes the page's export back, as a real user would.
5. **Build.** The session builds the picks, commits on the branch, and pushes it.
6. **PR + pr-qa.** A PR is opened in `proofs-in-the-wild`; the developer runs pr-qa; the before/after screenshots are checked against the actual diff.
7. **Record.** Transcript excerpts, prompts, screenshots, the review pages, timings and cost go into the stack folder's run report, and the results table at the top of the repo README is updated.

In the hand run (Next.js), Claude in Ben's session plays the developer: types the requests into the clean session, reads its pages, answers them, and writes a friction log. In scripted runs, a fixed "developer script" (prompts plus a rule for picking options, for example "always take the recommended option") plays the developer, and the README says so.

## What gets published

- Repo README: what this is, the results table (stack x skill: pass/fail, time, cost, link to run report), how to rerun, and a "what broke and what we fixed" section linking Proofs PRs.
- Per stack: a run report with the prompts, transcript excerpts, the friction log, the review pages and the PR.
- Review pages (working log, design review, pr-qa) must be viewable by strangers. claude.ai artifact links are private by default, so the page HTML is also committed to the repo and served with GitHub Pages. Ben's no-committed-review-artifacts rule is for his Rails repo, not this showcase; embedded screenshots stay in these pages because they are the point. Ben's private context must never appear in them.
- Before/after screenshots appear in each PR body (as pr-qa produces them) and in the run report.

## Feedback to Ben

After the Next.js hand run, and before any runner work, Claude gives Ben a friction report on a published page: each problem a stranger hit in working-log, design-review and pr-qa, ranked by how badly it would hurt a first-time user, each with a proposed Proofs fix. Ben approves fixes one by one; fixes ship as normal Proofs PRs. The same report follows the Django run.

## Constraints

- Runs bill to Ben's Claude subscription. Each run should report its token use and cost so the results table is honest and Ben can see the spend.
- Laptop limits: at most two test runs at once on Ben's laptop; dev servers on free ports; clean up servers and temp dirs after each run.
- GitHub: `gh` is authenticated as workingBen. Pushes go only to `proofs-in-the-wild` feature branches; demo PRs are closed and kept as records, not merged (see "Rules settled").
- American English throughout.

## Left to the builder

- Exact mechanism for the clean-room config (for example `CLAUDE_CONFIG_DIR` pointing at an empty directory) and how it authenticates, verified before the first run.
- Which official starter to use per stack, provided it has a real styled landing page and a license that allows copying.
- Runner language and structure (likely Python or a shell script driving `claude -p` / the Agent SDK with streamed transcripts).
- Results table format, run-report layout, GitHub Pages setup.
- How the scripted developer reads a review page and produces its export.

## Ben's call: the honest stranger test for pr-qa

Ben, 2026-11-21: the demo repo ships only what a normal project of that stack has. No pr-qa screenshot producer, page map or seed script is prepared in advance, and there are no GitHub Actions. The clean session must set up pr-qa's screenshots from pr-qa's own instructions. Every stumble is recorded as a Proofs problem; likely fixes (such as a built-in local screenshot fallback that needs no Actions artifact) go to Ben as Proofs PRs. The runner, once built, captures whatever setup the hand run proved, but never pre-installs it in the baseline.

## Ben's call: stacks, order and cadence (2026-11-21)

Ten stacks, tested and published one at a time, one or two per day, in this order: Next.js, Django, Vue (Vite), Laravel, Ruby on Rails, ASP.NET Core, SvelteKit, Angular, Spring Boot, Astro. Each stack's folder goes public once Ben has reviewed its run, instead of the whole repo going public at once. This replaces "Developer 3: Django" as the only second stack; the runner plan (Phase 3) is written after the Next.js friction report and covers the stacks in this order.

## Rules settled after the builder check (Claude's calls)

- **Pass, per skill.** A skill passes when the clean session finishes it with no outside help beyond what a real user does: typing requests, approving the session's permission prompts, and answering its pages. Any hand fix to the environment or the code is a fail for that skill, recorded with what was fixed. pr-qa additionally must show screenshots of exactly the pages the diff changed, judged by the developer (Claude) in the hand run and by an LLM judge comparing screenshots to the diff in scripted runs; the judge's verdict and reasoning are published with the row.
- **Page mode.** The hand run uses whatever a normal logged-in user gets (claude.ai artifacts if the tool is present). Scripted runs use Proofs' file mode (`PROOFS_PAGES=file`) so anyone can reproduce them without a claude.ai account. Both modes are reported.
- **Versions.** Each results row records the Proofs commit, the Claude Code version and the model. Rows are history: a rerun adds a row, it never overwrites one. The runner installs Proofs from a pinned ref given on the command line, defaulting to the latest.
- **Baseline and PRs.** Each stack folder has a `baseline-<stack>` tag. Every run branches from it. Demo PRs are not merged; after pr-qa they are closed and kept as the record, labeled with the stack and run id. pr-qa is always invoked with the run's own PR number so other open PRs never enter its scope. (This replaces "merging a demo PR into main is fine" above.)
- **Who can rerun.** Ben reruns against this repo. The runner takes `--repo owner/name`, and the repo is a GitHub template, so an outsider can rerun against their own copy with their own `gh` and Claude logins. Outsiders who just read the evidence need nothing.
- **Coverage.** The runner covers both stacks, so Next.js gets a hand row and a scripted row (the comparison is itself interesting). Ben's Rails use is described in the README as context, not a table row. Start with one scripted trial per stack; add trials (to report a pass rate) only after Ben sees the cost of one.

## Claude's calls (for Ben to check)

- Repo name `proofs-in-the-wild`.
- Built private, made public after Ben reviews the finished Next.js run.
- Review page HTML is committed in this repo (an exception to the Rails repo's rule, because here the pages are the deliverable).
- Claude plays the developer in the hand run; scripted runs disclose that a script played the developer.
