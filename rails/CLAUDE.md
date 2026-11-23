# CLAUDE.md

A marketing landing page built with Ruby on Rails.

## Setup

```bash
bundle install
bin/rails server -p 3314   # http://localhost:3314
```

No database, no master key and no environment variables are needed in development.

## Stack

- Rails 8.1 (Action Controller and Action View only, no Active Record), Ruby 3.2+ (tested on 3.4.9), Puma
- Tabler 1.5.1 (a Bootstrap 5 UI kit): compiled CSS committed in `app/assets/stylesheets/tabler.css`, JS vendored in `vendor/javascript/tabler.esm.js`
- Propshaft asset pipeline, importmap-rails, Turbo and Stimulus; no Node build step
- Theme: light, monospace font, blue primary, set as `data-bs-theme-*` attributes on `<html>`

## Layout

- `app/views/application/landing.html.erb`: the landing page (header, hero, features, about, pricing, get started, footer) and its scroll script
- `app/views/layouts/plain.html.erb`: the HTML shell, stylesheet and importmap tags
- `app/assets/stylesheets/application.css`: the page's own styles (loaded after `tabler.css`)
- `app/helpers/settings_helper.rb`: theme values for the `<html>` attributes; `app/helpers/application_helper.rb`: `inline_svg`
- `app/assets/images/`: logo, dashboard screenshot and illustrations
- `app/controllers/application_controller.rb`, `config/routes.rb`: the one route (`/`), plus `/up`
- `config/importmap.rb`, `app/javascript/`: JavaScript entry point and Stimulus controllers
