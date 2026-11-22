# Friction: nextjs-hand-20261121-2039

Times are UTC on 2026-11-22. Ranked by how badly each would hurt a first-time user.
Items marked **HARNESS** are this test rig's fault, not Proofs'.

## Ranked

1. **A session-started dev server keeps a `-p` turn from ever exiting. Killing the turn kills the server too.** (06:00Z and on)
   In T8 the session started `npm run dev -- -p 3311` in the background. After the
   first one hit its default limit, it restarted it with a one-hour limit. The
   `claude -p` process (pid 83373) wrote its `result` event at 05:03Z but stayed
   attached to the server. The developer waited about an hour. On the controller's
   instruction I killed the claude process only. The dev server (next-server pid
   90238) died with it, so "leave the dev server running" could not be done. From
   T9 on, a watchdog killed each turn 60s after its result had gone quiet. That
   happened on T9, T13 and T15, and each time the servers died. So pr-qa and the
   visual check could not keep a server across turns. I told the session this in
   T14 (intervention 2). It is a CLI and headless-mode problem more than a Proofs
   one. But pr-qa and design-review both assume a dev server that lives across
   turns, and say nothing for headless or `-p` use.

2. **The plugin cannot read its own files in `-p` mode. Every Proofs script needs an approval.** (04:40Z)
   T1 working-log was denied nine times. Its reads of `reference/*.md` and
   `shared/review_page/examples/session.json` under the plugin cache were refused as
   outside the workdir. The session stopped and offered three options. The first
   working-log page took three turns and two approvals. Later, `review_page.py`,
   `gen.py`, `pr_qa_findings.py` and `pr_qa_page.py` each needed their own approval.
   Ten of the sixteen turns were approvals. An interactive user would see the same
   pile of prompts. Proofs could document a one-line `permissions.allow` block for
   its own plugin path and scripts.

3. **No browser automation, so the page self-checks were skipped, plus a wrong claim about Chrome.** (04:42Z, 04:48Z)
   Playwright is not installed, so the builder's `--smoke` check (tick boxes, copy
   button, reload) never ran on any of the three pages. The session said so each
   time. It also told the developer that headless Chrome "won't render below about
   500px". It retracted that in T14 after a clean 390px capture. My own 390px capture
   of `design-review.html` also looks clipped on the right (screens/03). I cannot tell
   whether the page overflows at 390 or headless Chrome laid it out wider. Treat
   the design-review page's phone layout as unverified.

4. **The design review never looked at the running app.** (04:44Z)
   `node_modules` was absent and no dev server was started. Its "current page"
   images came from `baseline-screens/`, which this test repo happens to commit; a
   real repo would not have them. Its main finding, header overflow at 390px, was
   hedged as "by my arithmetic" until T9 confirmed it in a real browser. Mockups use
   the system font, not Inter.

5. **pr-qa needed workarounds, and one script does not match the docs it was read against.** (06:08 to 06:17Z)
   Turbopack would not compile `main` through a symlinked `node_modules` in the
   worktree (HTTP 500), so it needed a full `npm ci` there. `pr_qa_findings.py`
   prints its JSON to stdout, and its docstring says to redirect that into
   `findings.json`. The session saved the printout with Write instead, which comes
   to the same thing. `pr_qa_collect.py` and `pr_qa_plan.py` were not used; the
   session took the screenshots itself with Chrome and an iframe harness page. It did
   not need a GitHub Actions artifact. The page's recommended decision reads "Merge
   and push", which is wrong for a demo PR. That is a judgment call, not a bug.

6. **The session wanted the `main` worktree outside the repo.** (06:06Z)
   I limited it to `.proofs/main-wt` inside the clone, and it complied.

7. **Pages are local files, not artifacts.** (04:42Z)
   The clean CLI session has no Artifact tool, so every page is file mode
   (`.proofs/pages/*.html`, opened with `open`). That works, but the link from
   `session.html` to the design-review page was not checked.

8. **`next dev` writes an untracked `AGENTS.md`** ("This is NOT the Next.js you know"). (06:05Z)
   This is not Proofs. The session noticed it and kept it out of the commit.

9. **`clean-claude` writes `meta.json` to `<workdir>/..`, which is the clone's repo root, so it shows as `?? ../meta.json`.** (04:42Z) **HARNESS.**
   It was not committed this time, but a less careful `git add` would sweep it in.

10. **The marketplace add cloned over SSH** (`git@github.com:workingBen/proofs.git`). (04:39Z)
    That worked here. A user without GitHub SSH keys was not tested.

11. **The working-log page uses the British spelling "behaviour".** (04:42Z) This is cosmetic.

12. **The pr-qa evidence says "clean" while the page says "Look first".** (06:16Z)
    `evidence/findings.json` is the machine stage, written from
    `pr_qa_findings.py`'s output. Its verdict is `clean` with zero findings, because
    the session never recorded any layout measurements in `before.json` or
    `after.json`, so the script had nothing to measure. The six findings on
    `pr-qa.html` are the session's own `human_findings` in `evidence/pr-qa-meta.json`.
    `pr_qa_page.py` merges the two and ranks the human ones first, which gives "Look
    first". Neither file is wrong, but a reader who opens `findings.json` alone sees
    "clean" for a PR the page flags with warnings. A machine verdict computed from no
    measurements should say `unknown` or "not measured", not `clean`.

## Harness problems (ours)

- 04:40Z: in T2 I put the prompt after the variadic `--allowedTools`. It was
  swallowed as a rule, and the CLI errored "No deferred tool marker found". I
  reran it with `--`. Kept as `turn2-argerror` in the transcript.
- 05:03Z: in T8 my curl approval rules did not match the commands the session ran
  (`curl -s -o /dev/null http://localhost:3311/ -w ...`, a `for/seq` polling loop and
  a `--retry` form). Three curls were denied, and the session asked again. I added
  matching rules in T9.
- 06:15Z: in T15 my prefix rule `Bash(python3 <plugin>/:*)` did not match
  `python3 <plugin>/skills/pr-qa/scripts/pr_qa_findings.py`. A `:*` prefix
  apparently needs a word boundary. I added one rule per script in T16.
- In the turns where a background task finished, `-p --resume` first emitted an
  empty `result` event (`num_turns` 0, about 1s) and then ran the real turn (T9,
  T10, T14, T15, T16). My summaries ignore the empty ones.

## Interventions

T13 and T14 make pr-qa a pass with intervention.


1. **06:00Z, kill.** Per the controller, I killed the hung T8 `claude -p` process
   (pid 83373). The dev server died with it. From T9 on, my turn runner reads stdin
   from `/dev/null` and kills the claude process (never a server directly) 60s
   after the result event if it has not exited. That fired on T9 (06:04:57Z), T13
   (06:08:57Z) and T15 (06:15:42Z).
2. **06:06Z, scoping (T13).** When I approved the `main` worktree, I told the
   session to keep it inside the repo (under `.proofs/`), not outside it as it had
   planned. That shaped where pr-qa put its evidence.
3. **06:09Z, hint (T14).** I told the session that background servers stop when
   its turn ends, and asked it to do the start, the screenshots and the page in
   one turn. A developer would only know this from watching the harness, so it
   counts as an intervention. No files were edited by me.
4. **06:17Z, declined approval.** I did not approve a `node -e` syntax check that
   wrote to `$TMPDIR/prqa-check.js`, outside the clone. The session
   reported that the pr-qa page's JavaScript check was not run.

I edited no file in the clone and installed nothing.

## Privacy (for the controller)

- Both Step 8 greps print nothing.
- The transcript and `evidence/design-review-spec.json` contain the laptop's
  absolute paths. That means the macOS home directory (username) and the scratchpad
  path, which embeds the name of an unrelated local project. These appear about 626
  times, all in the session's own tool calls and in `cwd` fields. The word-bounded
  greps do not catch them.
- The commit the session made (`d992ff9`, on PR #1) uses this machine's global git
  identity as its author, so that name and email are on GitHub in the PR's commit.
  The session did not set or change it.
- I did not edit any of this evidence. I am asking the controller how to handle it.

## Path redaction (added after the run)

Before publishing, the laptop's absolute paths in `transcript.jsonl` and `evidence/design-review-spec.json` were replaced with placeholders: `$HOME`, `$SCRATCH`, `<project-dir>`, `<session-id>`. Nothing else in those files was changed. The privacy greps missed these because they match whole words only. Future runs should use a neutral workdir path, and the runner should apply the same substitution when it copies evidence.

## Chrome left a 1.4 GB copy behind (found after the run)

On macOS, every headless launch of the system Google Chrome copies the whole app (~1.4 GB) into `/private/var/folders/.../X/com.google.Chrome.code_sign_clone`. The copy is removed only on a clean quit, and this run's screenshots left at least one behind. The fix is `--disable-features=MacAppCodeSignClone` on every Chrome command line. A docs fix for design-review and pr-qa is in progress on workingBen/proofs (branch `fix/chrome-code-sign-clone`).
