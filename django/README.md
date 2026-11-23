# Django SaaS Boilerplate landing page

A marketing landing page: header, hero, features grid, "built with" band, how-it-works steps, pricing, call to action and footer, plus separate Features and Pricing pages. Django templates, Tailwind CSS from its CDN, no database, no environment variables.

## Getting started

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver 3312
```

Open http://localhost:3312. Tested with Python 3.15 and Django 6.0 (Django 6.0 needs Python 3.12 or newer).

## Where this came from

Copied from the landing app of Django SaaS Boilerplate:
https://github.com/eriktaveras/django-saas-boilerplate
(commit bfec043941eea0a9c53f278c21a6c95777019c60). License: MIT, Copyright (c) 2024 Erik Taveras (see `LICENSE`).

Changes from the original so it runs on its own: kept only `apps/landing`, `templates/base.html`, `templates/landing/` and the `core` project package; dropped the accounts, dashboard and subscriptions apps along with django-allauth, Stripe, htmx, WhiteNoise, crispy-forms, django-tailwind, python-dotenv and dj-database-url; `DEBUG` defaults to on so no `SECRET_KEY` is needed locally; no database (`DATABASES = {}`); removed the admin, the unused `static/` folder and the landing app's `admin.py`; the landing tests use `SimpleTestCase`. Links to login, signup, the dashboard and checkout now point to `#`. The page copy still describes the original kit's auth and payments features.
