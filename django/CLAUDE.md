# CLAUDE.md

A marketing landing page built with Django.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver 3312   # http://localhost:3312
python manage.py test             # landing page tests
```

## Stack

- Django 6.0, Python 3.12+ (tested on 3.15), no database
- Tailwind CSS from the Play CDN, configured inline in `templates/base.html`
- Space Grotesk (Google Fonts), Font Awesome 6, Alpine.js for the mobile menu

## Layout

- `templates/landing/home.html`: the landing page (hero, features, built with, how it works, pricing, call to action)
- `templates/base.html`: header, footer, theme tokens and CDN links
- `templates/landing/features.html`, `templates/landing/pricing.html`: the other two pages
- `apps/landing/views.py`: views (the features list for the home page lives here)
- `core/settings.py`, `core/urls.py`: project settings and routes
