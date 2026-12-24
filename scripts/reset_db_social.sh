#!/bin/bash

set -e

rm -f social.sqlite3

find social/migrations -name '0*.py' -delete
find catalog/migrations -name '0*.py' -delete

uv run python manage_social.py makemigrations catalog
uv run python manage_social.py makemigrations

uv run python manage_social.py migrate

rm -rf .mypy_cache

DJANGO_SETTINGS_MODULE=social_config.settings \
  uv run mypy catalog social
    
DJANGO_SUPERUSER_PASSWORD=admin \
  uv run python "manage_social.py" createsuperuser \
  --noinput \
  --username admin \
  --email admin@localhost

