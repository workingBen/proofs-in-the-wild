# CLAUDE.md

A marketing landing page built with SvelteKit.

## Setup

```bash
npm install
npm run dev -- --port 3315   # http://localhost:3315
```

`npm run check` type-checks with `svelte-check`; `npm run build` writes the production build.

## Stack

- SvelteKit 2, Svelte 5 (runes, TypeScript), Vite 6
- Tailwind CSS 4 (configured in CSS, through `@tailwindcss/postcss`) with daisyUI 5 components (`hero`, `card`, `btn`, `navbar`, `footer`, `mockup-browser`)
- One custom light theme, `saasstartertheme`, defined in `src/app.css`; no dark mode
- The home page is prerendered (`src/routes/(marketing)/+page.ts`)

## Layout

- `src/routes/+layout.svelte`: root layout (imports `app.css`, page-load progress bar)
- `src/routes/(marketing)/+layout.svelte`: navbar, mobile dropdown menu and footer
- `src/routes/(marketing)/+page.svelte`: the page: hero, feature cards (data and inline SVG icons in the `features` array), "See it in Action"
- `src/routes/+error.svelte`: error page
- `src/config.ts`: site name, URL and description
- `src/app.css`: Tailwind and daisyUI setup and the theme colors
- `static/`: favicon and images
