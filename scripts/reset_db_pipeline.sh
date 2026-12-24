#!/bin/bash

set -e

rm -f pipeline.sqlite3

find pipeline/migrations -name '0*.py' -delete
find catalog/migrations -name '0*.py' -delete

uv run python manage_pipeline.py makemigrations catalog
uv run python manage_pipeline.py makemigrations

uv run python manage_pipeline.py migrate

rm -rf .mypy_cache

DJANGO_SETTINGS_MODULE=pipeline_config.settings \
  uv run mypy catalog pipeline

DJANGO_SUPERUSER_PASSWORD=admin \
  uv run python "manage_pipeline.py" createsuperuser \
  --noinput \
  --username admin \
  --email admin@localhost

