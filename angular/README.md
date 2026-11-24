# Sakai landing page

A single-page marketing site: navbar with a light/dark toggle and a theme configurator, a hero on a pale blue-to-yellow gradient with an ellipse-clipped bottom edge, a grid of nine feature cards, a testimonial, a "Powerful Everywhere" section with phone and laptop mockups, three pricing plans and a four-column footer. Angular 22, PrimeNG 21 (Aura preset, emerald primary), Tailwind CSS 4 and the Lato font. No backend, no environment variables.

## Getting started

```bash
npm install
npm start -- --port 3316
```

Open http://localhost:3316.

## Where this came from

The landing page of Sakai (sakai-ng) by PrimeTek:
https://github.com/primefaces/sakai-ng
(commit 96d71496d685b5c110efd2875abaa2bf89a56ad2), with the styles from its `src/assets` submodule,
https://github.com/cetincakiroglu/sakai-assets (commit eaa70ece4cfa9aeb8f60b36dce5a422b6bae8003). License: MIT, Copyright (c) 2018-2026 PrimeTek (see `LICENSE.md`).

Changes from the original so it runs on its own:

- Kept the landing page only, served at `/`. Dropped the admin dashboard, UI kit, CRUD, auth, documentation and not-found pages and their layout (sidebar, menu, topbar, footer); kept the theme configurator and dark-mode toggle the landing navbar uses.
- Moved from Angular 21 to Angular 22, the current major. PrimeNG stays on 21.1.10, its last MIT release (PrimeNG 22 moved to a license-key model), so `package.json` has an `overrides` block that lets PrimeNG 21 accept Angular 22 as its peer.
- Cut `package.json` to the packages the landing page needs (no Chart.js, Quill, ESLint, Prettier or Karma), switched the builders from `@angular-devkit/build-angular` to `@angular/build`, and removed `baseUrl` from `tsconfig.json` (TypeScript 6 rejects it).
- The npm scripts set `NG_BUILD_SASS_EMBEDDED=0`, so Angular compiles Sass with the pure-JavaScript compiler; its default native one needs macOS 14 or later.
- The template's images (hero screenshot, mockups, pricing art, testimonial logo, "new" badge, favicon) came from PrimeTek's CDN and are now local files in `public/`. The Lato font, loaded from a font CDN upstream, now comes from `@fontsource/lato`.
- The menu links pointed at `/landing` and the footer logo at `/pages/landing`; they now scroll within `/`. The Login and Register buttons pointed at the removed login page and now point to `/`.
- Dropped the upstream README, `.vscode/`, `vercel.json`, the flag sprite CSS (loaded from a CDN) and the demo styles; replaced `.gitignore` with a short one.

The page copy is the template's own placeholder Latin. The testimonial name and company are the template's fictional placeholders.
