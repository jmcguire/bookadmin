#!/bin/bash

rm -f db.sqlite3
find pipeline/migrations -name '0*.py' -delete

uv run python manage_pipeline.py makemigrations
uv run python manage_pipeline.py migrate
rm -rf .mypy_cache
uv run mypy pipeline

DJANGO_SUPERUSER_PASSWORD=admin \
  uv run python manage_pipeline.py createsuperuser \
  --noinput \
  --username admin \
  --email admin@localhost
