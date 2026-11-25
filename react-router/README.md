# Remix SaaS landing page

A single-page marketing site for a SaaS starter kit: a sticky navbar with a GitHub supporters badge, a hero with two calls to action over a faint grid and soft shadow, a "Built for Developers" strip of seven tool logos, a two-panel "Production Ready / Ready to Ship" band, six feature cards, three numbered steps, three pricing plans, six FAQs, a "Proudly Open Source" band and a footer with a light/dark/system theme switcher. React Router 7 in framework mode (server rendering on Vite), React 18 and Tailwind CSS 3 with shadcn/ui tokens, in a near-black and white palette. No backend, no environment variables.

## Getting started

```bash
npm install
npm run dev        # http://localhost:3318
```

The port is set in `vite.config.ts` (`server.port`, with `strictPort`). `npm run build` writes the client and server bundles to `build/`; `npm start` serves them. `npm run typecheck` generates the route types and runs `tsc`.

## Where this came from

Remix SaaS by dev-xo:
https://github.com/dev-xo/remix-saas
(commit cdedef9402664aae3d451217103bf2443acdf2f3). License: MIT, Copyright (c) 2024 Remix SaaS (see `LICENSE`).

Changes from the original so it runs on its own:

- Kept the landing page only, served at `/`, plus the small route that saves the theme choice in a cookie. Dropped authentication, onboarding, the dashboard, settings, admin, billing, Stripe webhooks, email, i18n, Prisma and the database, the honeypot and CSRF setup, and everything only those used.
- Ported it from Remix 2 (`@remix-run/*`, `remix-flat-routes`) to React Router 7 framework mode: `app/routes.ts` instead of file-based flat routes, `react-router` imports, generated route types, and a `Layout` export in `app/root.tsx`. The theme helpers moved to `app/utils/theme.ts` and read the cookie with the `cookie` package instead of the template's session storage.
- Cut `package.json` to the 13 runtime packages and 10 dev packages the page needs: no ESLint, Prettier, Vitest, Prisma, Stripe, React Email, remix-auth, remix-i18next or client hints.
- Added four sections below the original "Production Ready / Ready to Ship" band, written for this copy: six feature cards (`#features`), three steps (`#how-it-works`), three pricing plans (`#pricing`; the template's own Stripe config has a Free and a Pro plan) and six FAQs (`#faq`). The original page was a hero, the logo strip, that band and the open-source call to action.
- "Get Started" buttons that went to the template's login page now go to `#`. Links to the template's GitHub repository, its documentation and the author's X profile now point to `https://example.com/...`, and the footer credit reads "the Remix SaaS team" instead of the author's handle. The logo strip still links to each tool's own site.
- The `shadow.png` background and the favicon are the template's own local files; there are no remote images, fonts or analytics.
- Dropped the upstream README, docs, tests, `remix.init`, `.github/`, Docker and Fly.io files; replaced `.gitignore` with a short one.

A few flaws were planted blind for the held-out run; the list is sealed outside this repo until after that run.

The page copy is the template's own copy about itself. Nothing on the page names a real person.

Everything here runs as is on Node 22; no workaround was needed.
