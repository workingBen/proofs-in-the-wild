# SaaS Starter landing page

A single-page marketing site: navbar, hero with a gradient kicker and underlined headline, a grid of 18 feature cards, a "See it in Action" section with a browser mockup of an example site, and a footer with a sponsor slot. SvelteKit, Svelte 5, Tailwind CSS 4 and daisyUI 5, on a light cream theme with deep purple and pink. No backend, no environment variables.

## Getting started

```bash
npm install
npm run dev -- --port 3315
```

Open http://localhost:3315.

## Where this came from

The landing page of CMSaasStarter (SaaS Starter) by Steve Cosman / Critical Moments:
https://github.com/scosman/CMSaasStarter
(commit 2e61406c0764585031b40e657ebebf50187c8429). License: MIT, Copyright (c) 2023 Steve Cosman (see `LICENSE`).

Changes from the original so it runs on its own:

- Kept the marketing layout and the home page only. Dropped the account area, login, blog, pricing, contact, search, sitemap and RSS routes, the Supabase hooks, the database migrations and the email code, so there is no database, auth, payments or email service.
- Cut `package.json` to the 12 packages the landing page needs (no Supabase, Stripe, Resend, ESLint, Prettier or Vitest), and pruned `package-lock.json` to match with `npm install`, keeping the upstream versions.
- Dropped `patch-package` and its patch to `@sveltejs/kit`, which only affects production builds.
- Replaced `vite.config.ts` (the original also built a search index after every build) and `src/app.d.ts` (Supabase types).
- Links to the removed pages (Blog, Pricing, Account, Search, Contact Us, and the "Try It" buttons) now point to `/#`.
- Links to the author's company site now point to `https://example.com`, and the footer's sponsor ad for a real product is now an "Example Sponsor" placeholder.
- Dropped the upstream README, docs, `.vscode/`, `.env.example` and lint configs; added a short `.gitignore`.

The page copy is the template's own (it describes the template's features). Links such as "★ us on Github" and "Docs" still point to the original project. The screenshot in "See it in Action" is the template's own local image.
