# Proofs in the Wild: public README and website. Implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A README and a static GitHub Pages site, organized by skill, that leave every visitor thinking "this really works, and they've done a great job testing it", with every number and catch traced to committed evidence.

**Architecture:** One curated data file (`site-src/catches.json`), checked against the committed run pages by a validator, feeds a stdlib Python generator (`site-src/build.py`) that writes static HTML and CSS into `docs/`. That is Host Headroom's layout (`site-src/build.py` → `docs/`, Pages from `/docs` on `main`, no Actions). Numbers are computed from the data at build time, never typed in. Three owner checkpoints gate the work: the catches list, the design review, and the hero stills.

**Tech Stack:** Python 3 stdlib (`html.parser`, `json`, `unittest`), matching `bin/score-run`. Node + Playwright from the Proofs plugin for image crops and the hero frames. Static HTML/CSS, no framework.

**Spec:** `docs/superpowers/specs/2026-11-27-public-readme-and-site-design.md` (approved 2026-11-27). Read it before any task.

## Global Constraints

- A **catch** is a real problem a Proofs skill named on its committed page as something to decide on: a design-review item card or "Found by the capture" row, or a pr-qa findings row. "Mentioned" and "chat only" never count. **A pr-qa line confirming that a problem is fixed is a verification, not a catch.**
- Every catch carries a verbatim quote of the page's own words plus a link to the committed page. No catch without both.
- Each catch is labeled `planted` (in `flaws.json` before the run), `found-after` (post-hoc), or `found-in-app` (a real problem nobody planted).
- Numbers: **stacks tested** = stacks with at least one completed run (8 today); **problems caught** = distinct problems (the same flaw across runs counts once); **runs** = runs (13 today). Each links to the table on How we test that adds it up.
- Only catches the owner approved (`"approved": true`) appear on the site or in any number.
- Type: body 18px or more, nothing under 16px; 44px tap targets; no sideways scroll at 390; light and dark themes.
- American English, plain words, open layouts, few cards, monochrome SVG line icons, no emoji.
- Proofs' look from the Proofs repo's `BRAND.md` (the dark card, the italic orange "o").
- Never link to or publish `transcripts/`, `ev/` or raw evidence scripts. No session links, home paths (`/Users/`, `/home/`), family, client or laptop details. Business names in examples are fine.
- Site URL: `https://workingben.github.io/proofs-in-the-wild/`. "See the evidence" links go to the GitHub blob view of the committed file.
- Images on the site are resized copies (JPEG q80 or WebP, max 1200 px wide); full Proofs pages are never copied into `docs/`.
- Proofs has 13 skills; any "12 skills" text gets corrected.
- No `Claude-Session:` trailer in commits or PRs (the repo is going public). Keep `Co-Authored-By`.
- The generator must never delete or rewrite anything under `docs/superpowers/`.

## Review Focus

1. **A pr-qa "it's fixed" sentence imported as a catch.** `score.json` marks some pr-qa verifications `on_page` (e.g. astro-run3 "The mid-word break … is gone"). The importer must mark these `verification` and leave them out; a test pins it (Task 1).
2. **A quote that no longer matches the page**, because of whitespace, HTML entities or curly quotes. The validator compares normalized text (unescaped, whitespace collapsed, curly quotes folded) and fails loudly on a miss; a test covers entity and curly-quote cases (Task 1).
3. **Double counting.** The same planted flaw caught in three runs, or by both skills, must count once in "problems caught". A test with one flaw in two runs and two skills expects 1 (Task 4).
4. **A private path slipping into `docs/`** through a quote, an alt text or an image's file name. The build scans every output file for the audit's patterns and exits non-zero; a test plants `/Users/x` in a quote (Task 4).
5. **The 390 layout of a before/after pair.** Wide 1440 crops shrink to unreadable strips on a phone. Each catch picks the crop at the viewport the problem lives at (`viewports` in `score.json`/`flaws.json`), and visual QA checks a gallery at 390 (Tasks 3 and 6).

---

## File structure

- `site-src/catches.py`: catch schema, loading, the validator, the importer from `score.json`, and the counting functions.
- `site-src/catches.json`: the curated list (data; the owner reviews it).
- `site-src/review_catches.py`: turns `catches.json` into a Proofs review-page spec for the owner's checkpoint.
- `site-src/crops.cjs`: cuts each catch's before/after images from existing run screens.
- `site-src/build.py`: the generator, writing `docs/index.html`, `docs/skills/<skill>.html`, `docs/how-we-test.html`, `docs/site.css`, `docs/assets/…`.
- `site-src/privacy.py`: the private-pattern scan, shared by the validator and the build.
- `tests/test_site.py`: every test in this plan (unittest, the same style as `tests/test_score_run.py`).
- `README.md`, `assets/banner-{light,dark,mobile-light,mobile-dark}.svg`, `docs/assets/hero.gif` and `hero-dark.gif`.

---

### Task 1: Catch schema, validator and importer

**Files:**
- Create: `site-src/catches.py`, `site-src/privacy.py`, `tests/test_site.py`
- Create: `site-src/catches.json` (the importer's first output)

**Interfaces:**
- Produces:
  - A catch is a dict: `id` (kebab, unique), `skill` (`"design-review"|"pr-qa"`), `stack`, `run_id`, `proofs` (version string from `result.json`), `kind` (`"planted"|"found-after"|"found-in-app"`), `problem` (one plain sentence, written for a visitor), `quote` (verbatim page words), `page` (repo-relative path of the committed page, e.g. `astro/runs/astro-run3-20261124-1535/pages/design-review.html`), `group` (distinct-problem key: the flaw id for planted flaws, else the catch id), `flaw_id` (planted only), `viewports` (list of ints), `shots` (`{"before": path, "after": path}`, both optional), `box` (optional `{"screen": path, "x","y","w","h"}`), `approved` (`null|true|false`), `note` (owner's note, optional).
  - `load(path) -> list[dict]`
  - `validate(catches, root) -> list[str]` (problem lines; empty means valid)
  - `import_scored(root) -> list[dict]` (drafts from every `*/runs/*/score.json`, `approved: null`)
  - `privacy.scan_text(text) -> list[str]` (matches of the audit's private patterns: `/Users/`, `/home/`, `claude.ai/code/session_`, `file://`, plus the list in `piw-handoff/briefs/2026-11-27-piw-public-audit.md` — copy the literal patterns into `privacy.py`).

- [ ] **Step 1: Write the failing tests** in `tests/test_site.py`, class `Catches`, using a temp repo fixture built in `setUp` (one stack, one run dir with `result.json`, `score.json`, `pages/design-review.html`, `pages/pr-qa.html`, `flaws.json`):
  - `test_valid_catch_passes`: a catch whose quote is on its page → `validate(...) == []`.
  - `test_quote_not_on_page_fails`: altered quote → one problem line containing the catch id and `quote not on page`.
  - `test_quote_matches_through_entities_and_curly_quotes`: page has `&ldquo;sections without headings&rdquo;` and `&amp;`, quote has `“sections without headings”` and `&` → valid.
  - `test_planted_needs_its_flaw_and_an_on_page_score`: `kind: planted` with a `flaw_id` missing from `flaws.json` → problem; present but scored `missed` for that skill → problem.
  - `test_page_must_be_that_skills_page`: `skill: pr-qa` pointing at `design-review.html` → problem.
  - `test_private_path_in_any_field_fails`: `/Users/someone/x` in `problem` → problem naming the field.
  - `test_import_skips_pr_qa_verifications`: `score.json` has pr-qa `on_page` quotes "The off-center steps column at 1440 is fixed" and "the sideways scroll is gone" → `import_scored` returns no pr-qa catch for them. Rule: a pr-qa quote matching `\b(is|are) (fixed|gone|resolved)\b|\bno longer\b|\breads well\b|\brender(s)? evenly\b|\breadable at the new\b` (case-insensitive) is a verification.
  - `test_import_keeps_design_review_on_page`: a design-review `on_page` flaw becomes one draft with `kind: planted`, `group == flaw_id`, `quote` from `score.json`, `page` from `where` under the run's `pages/`, `proofs` from `result.json`, `approved: None`.

- [ ] **Step 2: Run the tests to see them fail.** `python3 -m unittest tests.test_site -v` → errors (module not found).

- [ ] **Step 3: Implement `site-src/privacy.py` and `site-src/catches.py`** to the interfaces above. Text normalization for the quote check: strip tags with `html.parser`, `html.unescape`, fold `“”‘’` to straight quotes, collapse whitespace, compare case-sensitively. Tests import from `site-src` by inserting its path on `sys.path`.

- [ ] **Step 4: Run the tests to see them pass.** Same command → OK.

- [ ] **Step 5: Seed the data.** `python3 site-src/catches.py import > site-src/catches.json` (add a `main()` with subcommands `import` and `check`). `python3 site-src/catches.py check site-src/catches.json` → exit 0.

- [ ] **Step 6: Commit.** `git add site-src/catches.py site-src/privacy.py site-src/catches.json tests/test_site.py` and commit "Site data: catches schema, validator and importer from score.json".

### Task 2: Curate the unscored runs, then the owner's review of the list (CHECKPOINT 1)

The eight runs without `score.json` (Next.js ×3, Django ×2, Rails, SvelteKit, Vue) plus any `found-after` / `found-in-app` items in the scored runs' pages that the importer cannot see.

**Files:**
- Modify: `site-src/catches.json`
- Create: `site-src/review_catches.py`

**Interfaces:**
- Consumes: Task 1's schema, `validate`, `load`.
- Produces: `review_catches.py CATCHES OUT_SPEC` writes a Proofs review-page spec (the builder is `shared/review_page/review_page.py` in the Proofs plugin; read its `reference/review-page.md`). One section per skill, one item per catch, decisions `accept`/`deny`/`revise`. Each item shows `problem`, the `quote` in a blockquote, kind, stack, run, Proofs version and a link to the page on GitHub.

- [ ] **Step 1: Curation pass, one run at a time.** Read each committed `pages/design-review*.html` and `pages/pr-qa*.html`. For every design-review item card, every "Found by the capture" row and every pr-qa findings row that names a problem, add a catch with a verbatim quote. Skip verifications (Global Constraints). Label `planted` only when the stack's `flaws.json` existed before the run (check `git log --diff-filter=A -- <stack>/flaws.json` against the run date); otherwise `found-in-app`, or `found-after` when a later `flaws.json` lists it post-hoc. Write `problem` in plain words for a visitor, with no Proofs jargon.

- [ ] **Step 2: Validate.** `python3 site-src/catches.py check site-src/catches.json` → exit 0. A miss means fix the quote, never loosen the check.

- [ ] **Step 3: Test the review spec.** In `tests/test_site.py`, `test_review_spec_has_one_item_per_catch_grouped_by_skill`: 3 catches across 2 skills → 2 sections, 3 items, each item's HTML contains the quote and a `github.com/workingBen/proofs-in-the-wild/blob/main/` link. Run it, see it fail, implement `review_catches.py`, see it pass.

- [ ] **Step 4: Build and smoke the page.** `python3 site-src/review_catches.py site-src/catches.json /tmp/catches-spec.json`, then the Proofs builder `--out` and `--smoke` → `problems: []`.

- [ ] **Step 5: Commit** `site-src/catches.json site-src/review_catches.py tests/test_site.py`: "Site data: curated catches from every run, and their review page".

- [ ] **Step 6: CHECKPOINT (controller).** Publish the page as an artifact with `db` and `comments`, put it on the session page, and wait for the owner's answers. Write them into `catches.json` (`approved`, `note`). A `revise` gets its wording changed and is shown again. Commit "Site data: the owner's review of the catches".

### Task 3: Catch images

**Files:**
- Create: `site-src/crops.cjs`, `docs/assets/catches/<id>-before.jpg`, `<id>-after.jpg`
- Modify: `site-src/catches.json` (`box` per approved catch)

**Interfaces:**
- Consumes: approved catches, with `shots` and `box`.
- Produces: `node site-src/crops.cjs site-src/catches.json docs/assets/catches` writes `<id>-before.jpg` and `<id>-after.jpg` (max 1200 px wide, JPEG q80) per approved catch with a `box`. Where a catch has no usable before/after, it writes `<id>-page.jpg` cut from the run's committed Proofs page screenshot (`screens/design-review-page-*.png` or `pr-qa-page-*.png`). Prints one line per catch and exits 1 if any approved catch ends up with no image.

- [ ] **Step 1: Set boxes.** For each approved catch, pick the screen at the viewport the problem lives at (its `viewports`; prefer 390 when listed) and record the box around the problem, plus 24 px of margin. Same box on before and after.
- [ ] **Step 2: Write the failing test** `test_crops_writes_both_images_and_fails_on_a_catch_without_any` (a 2-catch fixture with tiny PNGs; one without `box` or page shot → exit 1 and names it). Run it, see it fail.
- [ ] **Step 3: Implement `crops.cjs`.** Find Playwright the way the Proofs plugin's `shared/review_page/launch.cjs` does; load the PNG in a page, then `screenshot({clip, type: 'jpeg', quality: 80})`, scaled to at most 1200 px wide.
- [ ] **Step 4: Run it on the real data, open five crops and check each one shows its problem.** The test passes.
- [ ] **Step 5: Commit** the script, the images and the boxes: "Site images: before and after crops of every approved catch".

### Task 4: Counting and the generator

**Files:**
- Create: `site-src/build.py`, `docs/.nojekyll`
- Modify: `tests/test_site.py`

**Interfaces:**
- Consumes: Task 1's `load`, `privacy.scan_text`; the run folders (`result.json`, `score.json`); the images from Task 3.
- Produces:
  - `catches.counts(catches, root) -> {"stacks": int, "problems": int, "runs": int}`: approved catches only; problems = distinct `group`; stacks = stacks with a run whose `result.json` shows completion; runs = run dirs.
  - `catches.runs_table(root) -> list[dict]`: per run, `run_id`, `stack`, `proofs`, completion, detection (from `score.json` if present, else `"not scored"`), PR link.
  - `python3 site-src/build.py` writes `docs/index.html`, `docs/skills/design-review.html`, `docs/skills/pr-qa.html`, `docs/skills/working-log.html`, `docs/how-we-test.html`, `docs/site.css`. It never touches `docs/superpowers/`, scans every file it wrote with `privacy.scan_text`, and exits 1 on any match.

- [ ] **Step 1: Write the failing tests:**
  - `test_one_flaw_in_two_runs_and_two_skills_counts_once` → `problems == 1`.
  - `test_unapproved_catches_are_not_counted_or_shown`: `approved: None` and `False` don't appear in the counts or in any page.
  - `test_every_number_links_to_how_we_test`: `index.html` contains `href="how-we-test.html#stacks"`, `#problems` and `#runs`, each next to its number.
  - `test_build_refuses_a_private_path`: a quote with `/Users/x` → exit 1, and the message names the file.
  - `test_build_leaves_docs_superpowers_alone`: a sentinel file under `docs/superpowers/` is unchanged after the build.
  - `test_no_link_to_transcripts_or_ev`: no `href` in any page contains `/transcripts/` or `/ev/`.
  - `test_type_floor`: no `font-size` under 16px in `site.css`, and body text is at least 18px.
- [ ] **Step 2: Run them, see them fail.**
- [ ] **Step 3: Implement the counts and the generator.** Pages are plain HTML strings from small functions (`page(title, body)`, `catch_figure(c)`, `skill_page(skill, catches)`); no template engine. Leave the layout minimal (a heading, sections and lists, unstyled galleries); Task 5 decides the design, and Task 6 builds it in.
- [ ] **Step 4: Run them, see them pass.** Then run `python3 site-src/build.py` on the real data → exit 0.
- [ ] **Step 5: Commit**: "Site generator: counts from the data, pages per skill, How we test, privacy scan".

### Task 5: Design review of Home and one skill page, then the hero stills (CHECKPOINTS 2 and 3, controller)

- [ ] **Step 1:** Run `/proofs:design-review` in **Redesign** mode (a new page) on the Task 4 output: Home and `skills/design-review.html`, with Host Headroom's `docs/index.html` and the Proofs `BRAND.md` as references and Host Headroom's site as the bar. Only what was asked: those two pages.
- [ ] **Step 2:** The owner picks. Record the picks in the ledger.
- [ ] **Step 3:** Hero candidates: 2 or 3 approved catches, each shown as three stills (the app's broken layout, the Proofs page naming it, the fixed page) in light and dark. Publish the stills and put the owner's answer buttons on that same page. The owner picks one.
- [ ] **Step 4:** Write the picks into the plan's ledger, the rules Task 6 builds to.

### Task 6: Build the picked design, README and banner

**Files:**
- Modify: `site-src/build.py`, `docs/site.css`, `README.md`
- Create: `assets/banner-light.svg`, `banner-dark.svg`, `banner-mobile-light.svg`, `banner-mobile-dark.svg`; `site-src/record_hero.cjs`; `docs/assets/hero.gif`, `hero-dark.gif`

**Interfaces:**
- Consumes: Task 5's picks, Task 4's generator, Task 3's images.
- Produces: the finished pages, plus `README.md` following Host Headroom's order: banner `<picture>` (4 sources), badges (Claude Code plugin, 13 skills, stacks tested, license, and an "in the wild" badge built from `counts()`), a one-line `<h3>` promise, the hero GIF `<picture>` (light and dark) with a plain `<sub>` caption, the three numbers, one line per skill linking to its page, "How we test", License. The README numbers sit between `<!-- counts:start -->` / `<!-- counts:end -->` markers that `build.py` rewrites.

- [ ] **Step 1: Write the failing tests:** `test_readme_counts_match_the_data` (after a build, the numbers between the markers equal `counts()`); `test_readme_has_no_12_skills`; `test_every_image_in_docs_exists_and_is_under_400kb`.
- [ ] **Step 2:** Build the picked design into `build.py` and `site.css`. Make the banners from the Proofs repo's `docs/brand` look (the dark card, the italic orange "o"). Record the hero from the picked stills with `record_hero.cjs`, in the same way as Host Headroom's `site-src/record_hero.cjs`.
- [ ] **Step 3:** Run the tests, see them pass. Run `python3 site-src/build.py` → exit 0.
- [ ] **Step 4:** Commit: "Site and README: the picked design, banner and hero".

### Task 7: Visual QA, link check, Pages

- [ ] **Step 1:** Run `/proofs:visual-qa` on every page at 390, 1280 and 1440, served by `python3 -m http.server` from `docs/`. Fix until it's clean: no text under 16px, 44px taps, no sideways scroll at 390, both themes. Open the shots yourself.
- [ ] **Step 2:** Link check: every `href` and `src` in `docs/` resolves (local files exist; GitHub blob links point to files committed on `main`). Add `test_every_local_link_resolves`.
- [ ] **Step 3:** Full suite: `python3 -m unittest tests.test_score_run tests.test_site` → OK.
- [ ] **Step 4:** Commit and open the PR (no session trailer). Merge after the owner looks at the published preview.
- [ ] **Step 5:** At public release (the separate cleaned-repo step): turn on Pages from `main` `/docs` in the public repo, then load `https://workingben.github.io/proofs-in-the-wild/` and check that it matches.
