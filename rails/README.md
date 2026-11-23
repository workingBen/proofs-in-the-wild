# Rails Tabler Starter landing page

A marketing landing page: fixed header, hero with a dashboard screenshot, "Batteries included" features list, an About section with an illustration, four-tier pricing, a "Get Started" call to action and a four-column footer. Rails 8.1 with the Tabler UI kit (Bootstrap 5), importmap and Propshaft. No database, no Node build, no environment variables, no master key.

## Getting started

```bash
bundle install
bin/rails server -p 3314
```

Open http://localhost:3314. Tested with Ruby 3.4.9 (Rails 8.1 needs Ruby 3.2 or newer).

## Where this came from

Copied from the landing page of Rails Tabler Starter by Tarun Vellishetty:
https://github.com/tarunvelli/rails-tabler-starter
(commit fe44d5690d0b5d0958c50c9e5dcd2b128b5a6e1a). License: MIT, Copyright (c) 2022 Tarun Vellishetty (see `LICENSE`).

Changes from the original so it runs on its own:

- Kept only the landing page: `app/views/application/landing.html.erb`, the `plain` layout, the four images it uses, the Stimulus/Turbo setup and the Rails boot files. Dropped the dashboard, spaces, users, roles, subscriptions, blog, admin, error pages, mailers, jobs, models, migrations, specs, Docker/Kamal files, the `.github` folder and `config/credentials.yml.enc`.
- Gemfile cut to rails, propshaft, puma, importmap-rails, turbo-rails, stimulus-rails (and tzinfo-data on Windows). Removed devise, devise_invitable, pundit, rails_admin, kaminari, dotenv, redcarpet, sqlite3, solid_cache/queue/cable, cssbundling-rails, jbuilder, bcrypt, bootsnap, kamal, thruster and the development/test gems. `Gemfile.lock` was regenerated for this Gemfile (Rails 8.1.4.1).
- No database: `config/application.rb` loads only Action Controller and Action View instead of `rails/all`; `config/database.yml` and the other storage, cable, queue and cache configs are gone. Only the development environment file is kept, trimmed of the Active Record, mailer, storage and Bullet settings.
- No Node build: the original compiled Tabler's Sass with yarn, sass and PostCSS. That output is committed as `app/assets/stylesheets/tabler.css` (built once from @tabler/core 1.5.1 with sass 1.104.0, autoprefixer and the original `postcss.config.cjs`), and the starter's own landing styles are `app/assets/stylesheets/application.css`. Tabler's JavaScript (`tabler.esm.min.js` from @tabler/core 1.5.1, used for the mobile menu) is vendored as `vendor/javascript/tabler.esm.js`; its source-map comment was removed. ApexCharts and jsVectorMap (dashboard only) are not pinned.
- Theme settings came from a database-backed `AppSettings` model; `app/helpers/settings_helper.rb` now returns that model's defaults (light, neutral, monospace font, blue, radius 1).
- The Login, Sign Up, Get Started, Choose plan, Contact us and Sign up! links pointed at Devise routes and now point to `#`, as does the Blog link. The dark-mode dashboard screenshot was dropped because the page is always light.
- Dropped the upstream README, `bin/dev`, `bin/setup` and other scripts, `package.json`, `yarn.lock` and the `public/` images the landing page does not use.

The page copy is the starter's own text: it describes Devise auth, a blog and multi-tenancy that this copy no longer includes, and the pricing tiers are placeholders. "View on GitHub" still links to the original project.
