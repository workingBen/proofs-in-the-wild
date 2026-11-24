# CLAUDE.md

A marketing landing page built with Angular.

## Setup

```bash
npm install
npm start -- --port 3316   # http://localhost:3316
```

`npm run build` writes the production build to `dist/`. Run Angular through the npm scripts, not a bare `ng`: they set `NG_BUILD_SASS_EMBEDDED=0`, without which Sass fails to compile on macOS older than 14.

## Stack

- Angular 22 (standalone components, zoneless change detection, TypeScript 6), built with `@angular/build`
- PrimeNG 21 with the Aura preset from `@primeuix/themes` (emerald primary), configured in `src/app.config.ts`; the theme's CSS variables are injected at runtime
- Tailwind CSS 4 (through `@tailwindcss/postcss`, `.postcssrc.json`) with `tailwindcss-primeui`, which maps PrimeNG's colors to utilities such as `bg-surface-0` and `text-muted-color`
- Light and dark mode: dark is the `.app-dark` class on `<html>`, toggled by the navbar button; the palette button opens a theme configurator
- PrimeIcons (`pi pi-*`) and the Lato font from `@fontsource/lato`
- Path alias `@/` maps to `src/`

## Layout

- `src/main.ts`, `src/app.config.ts`, `src/app.routes.ts`, `src/app.component.ts`: bootstrap, providers and the one route
- `src/app/pages/landing/landing.ts`: the page, assembling the widgets below
- `src/app/pages/landing/components/`: `topbarwidget.component.ts` (navbar and mobile menu), `herowidget.ts`, `featureswidget.ts` (feature cards and testimonial), `highlightswidget.ts`, `pricingwidget.ts`, `footerwidget.ts`
- `src/app/layout/`: the theme configurator, the dark-mode toggle and the `LayoutService` they share
- `src/assets/`: `styles.scss` (global SCSS and the layout partials in `layout/`) and `tailwind.css` (Tailwind setup and breakpoints)
- `public/`: favicon and images
