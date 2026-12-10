#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

python manage.py shell -c "from tenants.models import Business; import sys; sys.exit(0 if Business.objects.exists() else 1)" \
  || python manage.py seed_demo
