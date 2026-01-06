#!/bin/sh
set -e

# Run migrations and collectstatic, then start Gunicorn
python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec gunicorn djangoproject.wsgi:application --bind 0.0.0.0:8000 --workers 3
