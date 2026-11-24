# CLAUDE.md

A marketing landing page built with Astro.

## Setup

```bash
npm install
npm run dev   # http://localhost:3317
```

`npm run build` writes the static site to `dist/`; `npm run preview` serves it.

Astro 7's `astro dev` notices it is being run by an AI agent and starts the server in the background, then returns. Use `npx astro dev status`, `npx astro dev logs` and `npx astro dev stop` to manage it, or add `--ignore-lock` (`npm run dev -- --ignore-lock`) to keep it in the foreground.

## Stack

- Astro 7, static output, TypeScript
- Tailwind CSS 4 through `@tailwindcss/vite`, with `@tailwindcss/typography`; theme tokens (`--aw-color-*`, `--aw-font-*`) live in `src/components/CustomStyles.astro`, and Tailwind's setup and component classes (`btn-primary`, `bg-page`, `text-muted`) in `src/assets/styles/tailwind.css`
- Light and dark mode: dark is the `.dark` class on `<html>`, toggled by the navbar button; the default (`ui.theme` in `src/config.yaml`) follows the system setting
- Icons from `astro-icon` with the Tabler and Flat Color Icons sets (`tabler:*`, `flat-color-icons:*`)
- The Inter font from `@fontsource-variable/inter`
- Images go through Astro's `sharp` service (`src/components/common/Image.astro`)
- Site settings (name, URL, metadata, theme) in `src/config.yaml`, loaded by the small integration in `vendor/integration/` and imported as `astrowind:config`
- Path alias `~/` maps to `src/`

## Layout

- `src/pages/index.astro`: the page, assembling the widgets below with their copy
- `src/layouts/Layout.astro` (the `<html>` shell, fonts, styles, metadata) and `src/layouts/PageLayout.astro` (announcement bar, header, footer)
- `src/navigation.ts`: header and footer links
- `src/components/widgets/`: the page sections (`Hero`, `SocialProof`, `QuickStart`, `Features`, `Content`, `Steps`, `Features2`, `Timeline`, `Note`, `FAQs`, `Stats`, `CallToAction`, `Header`, `Footer`, `Announcement`)
- `src/components/ui/`: shared pieces (`Button`, `Headline`, `WidgetWrapper`, `Timeline`)
- `src/components/common/`: metadata, color-mode script, theme toggle, mobile menu, image helper, scroll animations
- `src/assets/images/`: the page images; `src/assets/favicons/`: favicons
