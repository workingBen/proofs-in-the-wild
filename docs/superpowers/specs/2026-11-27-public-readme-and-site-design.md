# Proofs in the Wild: public README and website

Status: draft for the owner's approval, 2026-11-27.

## Intent

proofs-in-the-wild goes public as a new repo built from a cleaned copy of this one
(decided 2026-11-27; the cleanup recipe is in the public-release audit). It is the
showcase for Proofs: real runs of the plugin on real apps across many stacks, with
the evidence kept.

Every visitor should leave thinking: **"This really works, and they've done a great
job testing it."** Same impression on every page, and for every skill added later.
The bar is Host Headroom's README and site (`workingBen/host-headroom`: README.md,
docs/index.html, checks.html, results.html).

## Goals

- A README as strong as Host Headroom's: banner (light, dark, phone), badges, a
  one-line promise, a hero picture of a real catch, three headline numbers, then
  short sections and links to the site.
- A static website served by GitHub Pages from the public repo, organized **by
  skill** (the owner's pick): a page per skill, each a gallery of that skill's best
  catches across all stacks.
- A "How we test" page with the method, grading, every run, and the honest limits
  and misses.
- New runs and new skills slot in without a redesign: a new skill is a new page in
  the same pattern; a new run updates numbers, galleries and tables.

## Non-goals

- Changing how runs are made or graded (the scoring method, `bin/score-run`, frozen
  matchers stay as they are).
- Running new stacks or skills for the launch. The site shows what exists; the
  honest-scoring plan's later runs feed it when they land.
- A blog, newsletter, analytics or comments.

## Anti-goals (a failure even if it ships)

- **Overclaiming.** Every number and every "caught" claim must trace to committed
  evidence in the repo. No catch is shown that a run's committed Proofs page did not
  actually name. No rounding up, no "dozens" when it is twelve.
- **Hiding the misses.** They are not on the first screen (the owner's call), but
  they are one click away on "How we test", stated plainly. A careful reader who
  finds them should trust the site more, not less.
- **Leaking anything private.** Same rules as the audit: no session links, home
  paths, family, client or laptop details. Business names in examples are fine.
- **A lab notebook first screen.** The 12-column table and the grading method do
  not lead.

## Audience

Developers deciding whether to install Proofs, arriving from the Proofs README, a
Show HN post or a shared link, often on a phone. Second: the owner's own network,
older readers included, so type stays large (body 18px+, nothing under 16px).

## The decisions so far

- **Lead with what Proofs caught and the results (A + B), not the misses**
  (owner, 2026-11-27).
- **Organized by skill** (owner, 2026-11-27).
- **New public repo from a cleaned copy; no Claude session links in it**
  (owner, 2026-11-27).

## Approaches considered (for the site's shape)

1. **By skill (picked).** A page per skill with its best catches across stacks. A new
   skill is a new page, which matches "more skills detailed as we go".
2. **By stack.** A page per stack, like the existing `site` branch. Answers "does it
   work on my stack?" but spreads each skill thin across nine pages.
3. **One long page.** Simplest, like Host Headroom's home page, but grows without
   bound as skills are added.

"Does it work on my stack?" is still answered: every catch is labeled with its
stack, galleries filter by stack, and "How we test" lists every run per stack.

## Structure (proposals; the owner sees designs before anything is built)

**Home**
- Proofs' look (from Proofs' BRAND.md: the dark card, the italic orange "o"), a
  one-line promise, and a hero: one real catch shown as three frames (the app's broken
  phone layout, the Proofs page naming it, the fixed page), as an animated GIF with a
  plain caption, in light and dark.
- Three big numbers, each linked to its evidence: stacks tested, problems caught,
  runs.
- One row per skill: the skill's name, what it does in a sentence, its best catch as a
  before and after, and "See all N catches".
- A short "How we test" teaser linking to the page.

**One page per skill** (design-review, pr-qa, working-log today; more later)
- What the skill does, in a sentence, and how it was exercised.
- A gallery of catches, each: before and after pictures, one plain sentence, the
  stack, the run, and a link to the committed evidence (the run's Proofs page or
  capture).
- A filter by stack.

**How we test**
- How a run works, how it is graded (completion and detection), pre-registered vs
  post-hoc flaws, frozen matchers.
- Every run in a table (today's README table moves here).
- The misses and known limits, plainly.

**README** is the short version of Home: banner, badges, hero, three numbers, a
sentence per skill with a link to its page, and "How we test". The current README's
method text moves to the site.

## Constraints

- Static HTML and CSS, no framework, no build step needed to view; a generator script
  in `bin/` builds the site from committed run data (result.json, score.json, the
  runs' pages and captures) so numbers never drift from the evidence.
- Served by GitHub Pages from the public repo (needs the repo public; the free plan has
  no Pages for private repos). Host Headroom serves from `docs/`; this repo already
  uses `docs/superpowers/` for specs and plans, so the site output goes somewhere that
  does not collide (builder's call, below).
- Light and dark themes, phone first, 16px floor, 44px tap targets, no sideways scroll
  at 390.
- Images: run evidence is large; the site uses resized WebP/JPEG copies, and the repo
  size stays reasonable.
- American English, plain words, the owner's design taste: open layouts, few cards,
  monochrome line icons, no emoji.

## Process

1. The owner approves this doc.
2. Plan (writing-plans), then build in steps, each shown to the owner:
   - **Gather the catches** from every run's committed evidence into one data file,
     each with its proof link. Shown to the owner as a list before any design, since
     the honesty of the whole site rests on it.
   - **Design review of Home and one skill page** with Proofs' own design-review
     (rendered options, the owner picks). Then the hero GIF as stills first.
   - Build the generator, pages and README; visual QA at 390, 1280 and 1440.
3. Ships with the public repo, after Proofs 1.11.0 merges.

## Calls made after the builder check (mine; the owner can overrule any)

1. **What a catch is.** A real problem that a Proofs skill named on its committed
   page as something to decide on: a design-review item card or "Found by the
   capture" row, or a pr-qa findings row. That is the "on page" status in the
   grading. "Mentioned" and "chat only" never count. Runs with `score.json` give their
   catches directly. The other runs (Next.js x3, Django x2, Rails, SvelteKit, Vue) get
   one curation pass that reads each committed page and records every qualifying
   item, with a quote of the page's own words and a link. Each catch is labeled
   **planted** (in `flaws.json` before the run), **found after** (post-hoc), or
   **found in the app** (a real problem nobody planted). The owner reviews the whole
   list before any design work starts.
2. **working-log** is how a session talks to its developer, not a problem-finder. It
   gets a skill page of a different kind: what it does, real session pages from the
   runs, and how every run used it. No catch gallery, and it adds nothing to "problems
   caught". Skills that find problems (design-review, pr-qa, and visual-qa or others
   once runs exercise them) get galleries.
3. **Pictures for each catch.** Crop the run's existing whole-page captures to the
   problem's region with Proofs' own crop tool (the one built for Refine). Where a run
   has no usable before/after, the catch shows the Proofs page's own card for it. No
   new captures or runs.
4. **Which runs count.** Every run counts, each labeled with its Proofs version.
   - **Stacks tested** counts stacks with at least one completed run: 8 today.
   - **Problems caught** counts distinct problems. The same flaw caught in three
     Astro runs counts once.
   - **Runs** counts runs.

   Every number links to the table on How we test that adds it up.
5. **Hero and banner.** I pick 2 or 3 candidate catches from the reviewed list. The
   owner picks one at the stills checkpoint. Frames come from existing run captures
   (before, the Proofs page, after). The banner and logo come from the Proofs repo's
   BRAND.md and its card renderer (`docs/brand`, `docs/cards`).
6. **Built from the cleaned copy.** The site and README are built in this private repo
   and travel with the cleaned history into the public repo. The site links only to
   pages and captures, never to `transcripts/`, `ev/` or raw evidence scripts. The
   generator refuses to publish any file that matches the audit's private patterns.
7. **Size and URL.** The site serves resized images only. "See the evidence" links go
   to the file on GitHub (blob view), so full Proofs pages aren't duplicated into the
   site. The URL is `https://workingben.github.io/proofs-in-the-wild/`, the project
   path, with no custom domain. The README links there.
8. **The `site` branch** (per-stack pages, behind on Astro and React Router) is on
   GitHub and checked out at `__agent-projects/piw-site`. Its pages and image crops
   are raw material. The by-skill design replaces its structure.

Also: Proofs has 13 skills now. The README's "12 skills" line gets corrected.

## Left to the builder

- Where the site output lives (`site/` with Pages from a workflow, or `docs/` with
  the specs moved).
- The generator's language (Python, matching `bin/score-run`).
- Exact image sizes and formats.
- Whether the existing `site` branch's per-stack pages are reused as stack filters or
  retired.
