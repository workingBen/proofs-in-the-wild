# CLAUDE.md

A marketing landing page built with React Router 7.

## Setup

```bash
npm install
npm run dev   # http://localhost:3318
```

`npm run build` writes the client and server bundles to `build/`; `npm start` serves the server build. `npm run typecheck` runs `react-router typegen` and `tsc`.

## Stack

- React Router 7 in framework mode (server rendering), on Vite 6, with React 18 and TypeScript
- Tailwind CSS 3 through PostCSS (`postcss.config.mjs`, `tailwind.config.ts`), with `tailwindcss-animate`; the shadcn/ui color tokens (`--primary`, `--card`, `--border` and the rest) live in `app/root.css`
- Light and dark mode: dark is the `.dark` class on `<html>`. The footer switcher posts to `/resources/update-theme`, which saves the choice in the `_theme` cookie; the root loader reads it back. "System" clears the cookie
- Icons from `lucide-react`; the logo strip's brand marks are inline SVG
- `Button` and `buttonVariants` (class-variance-authority) in `app/components/ui/button.tsx`; `cn()` in `app/utils/misc.ts`
- Path alias `~/` maps to `app/`

## Layout

- `app/routes.ts`: the route config (`/` and `/resources/update-theme`)
- `app/root.tsx`: the `<html>` shell, metadata, stylesheet, theme class and error boundary
- `app/routes/home.tsx`: the whole page (navbar, hero, logo strip, the two-panel band, `#features`, `#how-it-works`, `#pricing`, `#faq`, the open-source band and the footer), with its copy in the `FEATURES`, `STEPS`, `PLANS` and `FAQS` arrays at the top
- `app/routes/update-theme.ts`: the theme cookie action
- `app/components/`: `logo.tsx`, `theme-switcher.tsx` and `ui/button.tsx`
- `app/utils/`: `brand.ts` (site name and description), `theme.ts` (cookie and hooks), `misc.ts`
- `public/`: the favicon and `images/shadow.png`, the page background
