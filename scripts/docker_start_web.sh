#!/bin/sh
set -e

python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py init_db_roles
python manage.py seed_db
python manage.py init_app_roles

exec "$@"