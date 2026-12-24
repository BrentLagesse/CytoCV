#!/bin/bash
set -eu
umask 077

echo "${0}: running migrations."
python manage.py migrate --noinput

echo "${0}: starting gunicorn..."
exec gunicorn cytocv.wsgi:application \
    --bind 0.0.0.0:8000 \
    --timeout 120 \
    --workers 3
