# CLAUDE.md

A marketing landing page built with Vue 3 and Vite.

## Setup

```bash
npm install
npm run dev -- --port 3313   # http://localhost:3313
```

`npm run build` type-checks with `vue-tsc` and writes `dist/`.

## Stack

- Vue 3.5 (`<script setup>`, TypeScript), Vite 5
- Tailwind CSS 3 with shadcn-vue components (`src/components/ui`, built on radix-vue)
- lucide-vue-next icons, embla-carousel, vee-validate + zod for the contact form
- Light and dark themes via `@vueuse/core` (`src/components/ToggleTheme.vue`)

## Layout

- `src/App.vue`: the page, one component per section in order
- `src/components/*.vue`: the sections (Navbar, Hero, Sponsors, Benefits, Features, Services, HowItWorks, Testimonials, Community, Pricing, Contact, FAQ, Footer)
- `src/assets/index.css`: Tailwind layers and theme color variables (light and `.dark`)
- `tailwind.config.js`: theme tokens
- `public/`: images
