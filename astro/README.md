# AstroWind landing page

A single-page marketing site: an announcement bar, a sticky navbar with a dropdown and a light/dark toggle, a hero with an abstract astronaut illustration, a three-item social-proof strip, a "One command" quick-start band with a terminal mockup on a soft violet-and-pink glow, a six-item features list, three alternating image-and-checklist content blocks on pale blue, a numbered steps section, a nine-card widget grid, an alternating timeline, a philosophy note, six FAQs in an accordion, four count-up stats, a call-to-action card and a four-column footer. Astro 7, Tailwind CSS 4 and the Inter font, with a bright blue primary and a violet accent. No backend, no environment variables.

## Getting started

```bash
npm install
npm run dev        # http://localhost:3317
```

The port is set in `astro.config.ts` (`server.port`).

**When an AI agent runs it:** Astro 7's `astro dev` detects coding agents (Claude Code, Cursor and others) and starts the server in the background, returning straight away. Stop it with `npx astro dev stop`, check it with `npx astro dev status`, and read its output with `npx astro dev logs`. Pass `--ignore-lock` to keep it in the foreground instead (`npm run dev -- --ignore-lock`).

## Where this came from

AstroWind by Arthelokyo (formerly onWidget):
https://github.com/arthelokyo/astrowind
(commit 14e1a691f80548dcc36370847b1a02c0d0b12821, version 1.0.0-beta.66). License: MIT, Copyright (c) 2023 onWidget (see `LICENSE.md`).

Changes from the original so it runs on its own:

- Kept the home page only, served at `/`. Dropped the blog (posts, RSS feed, category and tag pages), the other home and landing page demos, the About, Services, Pricing, Contact, Terms, Privacy and 404 pages, the Decap CMS admin, and the widgets and layouts only those pages used. The blog is switched off in `src/config.yaml`, and the "Find out more content in our Blog" section is gone from the home page.
- Cut `package.json` from 40 packages to 18: no sitemap, MDX, Partytown, astro-compress, RSS, video and tweet embeds, ESLint, Prettier or `astro check`. The npm scripts set `ASTRO_TELEMETRY_DISABLED=1`.
- Inter came from the Fontsource CDN through Astro's Fonts API; it now comes from the `@fontsource-variable/inter` package, imported in `src/layouts/Layout.astro`.
- The four content and steps photos were remote Unsplash images (one showed real people). They are now simple local illustrations in `src/assets/images/` (abstract shapes, wireframes, a bar chart, a steps diagram), drawn for this copy. The hero illustration and the Open Graph image are the template's own local files.
- Removed the Google Analytics and Google site-verification hooks, the Twitter handles, the JSON-LD structured data block for the site, the Unsplash preconnect, and the GitHub-stars badge (loaded from shields.io) in the announcement bar.
- The menu now has one dropdown and three links that scroll within `/`. Footer and button links that went to the template's GitHub repository, the author's site and Astro's blog now point to `https://example.com/...`; links to removed pages are `#`. The site URL in `src/config.yaml` is `https://example.com`.
- Turned off Astro's dev toolbar, which floats over the page in development.
- Changed the British spellings in the FAQ copy to American ones (optimization, customized, colors).
- Dropped the upstream README, AGENTS.md, CLAUDE.md, `.agents/` skills, `.github/`, `.vscode/`, Docker, nginx, Netlify, Vercel, Cloudflare and StackBlitz files; replaced `.gitignore` with a short one.

The page copy is the template's own copy about itself. Nothing on the page names a real person.

Everything here runs as is, including `sharp` for image optimization; no workaround was needed.
