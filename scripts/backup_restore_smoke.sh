#!/usr/bin/env bash
set -euo pipefail
# CI-only disposable database. Never run against live patient data.
docker compose exec -T db pg_dump -U medluna -d medluna -Fc > /tmp/medluna-ci.dump
docker compose exec -T db createdb -U medluna medluna_restore_test
trap 'docker compose exec -T db dropdb -U medluna medluna_restore_test; rm -f /tmp/medluna-ci.dump' EXIT
docker compose exec -T db pg_restore -U medluna -d medluna_restore_test --exit-on-error < /tmp/medluna-ci.dump
docker compose exec -T db psql -U medluna -d medluna_restore_test -v ON_ERROR_STOP=1 -c 'SELECT count(*) FROM documents; SELECT version_num FROM alembic_version;'
echo "Synthetic database restore completed"
