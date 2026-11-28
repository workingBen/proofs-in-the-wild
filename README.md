<p align="center">
  <picture>
    <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/banner-mobile-dark.svg">
    <source media="(max-width: 700px)" srcset="assets/banner-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Proofs in the Wild: every catch, next to the exact words Proofs wrote." width="100%">
  </picture>
</p>

<p align="center">
  <!-- badges:start -->
  <img src="https://img.shields.io/badge/Claude_Code-plugin-c2410c" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/skills-13-1d1b17" alt="13 skills">
  <img src="https://img.shields.io/badge/stacks_tested-8-1d1b17" alt="8 stacks tested">
  <img src="https://img.shields.io/badge/license-MIT-6b6458" alt="MIT license">
  <a href="https://workingben.github.io/proofs-in-the-wild/how-we-test.html"><img src="https://img.shields.io/badge/in_the_wild-35_problems_caught_%C2%B7_13_runs-2f6b3a" alt="In the wild: 35 problems caught across 13 runs"></a>
  <!-- badges:end -->
</p>

<h3 align="center">Proofs skills, run on real web projects, with every problem they named shown next to the exact words they wrote.</h3>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.gif"><img src="docs/assets/hero.gif" width="100%" alt="A before and after slider sweeps across a React Router demo app on a phone. Before: three pricing plans squeezed side by side, each about 100 px wide. After: one plan per row. Beside it, what Proofs' design review wrote: This is a bug, not a taste call: the cards are unusable on a phone and cause the page-wide sideways scroll."></picture></p>
<p align="center"><sub><b>One real catch:</b> on a phone, the React Router demo's three pricing plans sat side by side. Proofs' design review named it in the words above, and the fix put one plan per row. Pictures from the run's own captures.</sub></p>

<!-- counts:start -->
[**8** stacks completed](https://workingben.github.io/proofs-in-the-wild/how-we-test.html#stacks) · [**35** problems caught](https://workingben.github.io/proofs-in-the-wild/how-we-test.html#problems) · [**13** runs](https://workingben.github.io/proofs-in-the-wild/how-we-test.html#runs)
<!-- counts:end -->

[Proofs](https://github.com/workingBen/proofs) is a Claude Code plugin of 13 skills. This repo runs it on small demo apps across many web stacks, as a developer who is not its author would, and keeps the evidence: every page Proofs wrote, every capture, and a grade for every run. The site shows it by skill: **[workingben.github.io/proofs-in-the-wild](https://workingben.github.io/proofs-in-the-wild/)**.

## The skills

- **[Design review](https://workingben.github.io/proofs-in-the-wild/skills/design-review.html)**: shows rendered options for a layout or visual change before it is built, and reports what it finds on the page.
- **[PR QA](https://workingben.github.io/proofs-in-the-wild/skills/pr-qa.html)**: checks a pull request by showing the change in the running app, before and after.
- **[Working log](https://workingben.github.io/proofs-in-the-wild/skills/working-log.html)**: keeps one page that holds what is waiting on the person, what was checked and what was decided, so a session can be followed without reading a terminal.

## How we test

Each run starts from a small demo app on one stack. A fresh Claude Code session installs Proofs, asks for a working log and a design review, works the review to completion, opens a pull request, and runs PR QA. Every run is graded for completion, and stacks with flaws written down before the run are also graded for detection by `bin/score-run`, from the committed files, with no model. A problem counts once, however many runs or skills caught it, and only after a person approved it.

How a run is graded, every run in one table, and every flaw Proofs missed: **[How we test](https://workingben.github.io/proofs-in-the-wild/how-we-test.html)**.

The site is built from the committed data by `python3 site-src/build.py`, which also rewrites the numbers and badges above.

## License

[MIT](LICENSE)
