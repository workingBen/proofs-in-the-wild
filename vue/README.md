# Shadcn/Vue landing page

A single-page landing site: navbar, hero with a product screenshot, sponsors marquee, benefits, features grid, services, how-it-works steps, testimonials carousel, community call to action, pricing, contact form, FAQ and footer, with a light/dark toggle. Vue 3, Vite, TypeScript, Tailwind CSS and shadcn-vue components. No backend, no environment variables.

## Getting started

```bash
npm install
npm run dev -- --port 3313
```

Open http://localhost:3313.

## Where this came from

Copied from Shadcn/Vue Landing Page by Leopoldo Miranda:
https://github.com/leoMirandaa/shadcn-vue-landing-page
(commit 8578cba17b754f28316a78a289c2a5df6373335d). License: MIT, Copyright (c) 2024 Leopoldo Miranda (see `LICENSE`).

Changes from the original so it runs on its own:

- `package-lock.json` was regenerated with `npm install`, because the upstream lock file no longer matched `package.json` and `npm ci` refused it.
- Removed the Team section (`Team.vue`, its entry in `App.vue` and its navbar link): it loaded every photo from Unsplash and pravatar.cc at runtime and linked to the author's personal social accounts.
- Images that were loaded from other sites at runtime are gone: the testimonial avatars show their initials fallback instead of the radix-vue logo, and the navbar's Features dropdown shows the local `public/demo-img.jpg`.
- The author's email address was replaced with `hello@example.com` in the contact section and form, and removed from `package.json`.
- Dropped the upstream README, `.gitignore` and `.vscode/`; added a short `.gitignore`.

The page copy is the template's placeholder text (lorem ipsum, made-up plans and testimonials). Links such as "Github repository" still point to the original project.
