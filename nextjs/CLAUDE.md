# CLAUDE.md

A marketing landing page built with Next.js.

## Setup

```bash
npm install
npm run dev -- -p 3311   # http://localhost:3311
```

## Stack

- Next.js 16 (App Router), React 19, TypeScript
- Tailwind CSS 3 with shadcn/ui-style components (`components/ui`)
- lucide-react icons, Inter via `next/font/google`

## Layout

- `app/page.tsx`: the landing page (header, hero, features, call to action, footer)
- `app/layout.tsx`: root layout and metadata
- `app/globals.css`: Tailwind layers and theme variables
- `tailwind.config.js`: theme tokens
