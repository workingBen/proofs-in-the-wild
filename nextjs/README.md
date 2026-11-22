# Vercel Microfrontends marketing page

A single-page marketing site: header, hero, features grid, call to action and footer. Next.js App Router, Tailwind CSS, no database, no environment variables.

## Getting started

```bash
npm install
npm run dev -- -p 3311
```

Open http://localhost:3311.

## Where this came from

Copied from the `apps/marketing` app of the Vercel Microfrontends multi-zones example:
https://github.com/vercel/examples/tree/main/microfrontends/nextjs-multi-zones/apps/marketing
(commit a4b4827297bec79b81ddb2ff22a53089ebe88cd8). License: MIT, Copyright (c) 2023 Vercel, Inc. (see `LICENSE`).

Changes from the original so it runs on its own: removed the Vercel Microfrontends, Toolbar, Analytics and Speed Insights packages and config; `Link` now comes from `next/link`; `dev` runs plain `next dev`; inlined the shared tsconfig; dropped the sibling docs app, so the "/docs" link goes nowhere.
