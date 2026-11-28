#!/usr/bin/env bash
set -euo pipefail
# Disposable CI database only.
test "${CI:-}" = true
sql(){ docker compose exec -T db psql -U medluna -d "$1" -At -v ON_ERROR_STOP=1 -c "$2"; }
sql medluna "INSERT INTO documents VALUES ('backup-test','2026-01-01','needs_human_review',123,'synthetic-owner');"
query="SELECT id,created_at,status,size_bytes,owner FROM documents ORDER BY id;"
before=$(sql medluna "$query")
docker compose exec -T db pg_dump -U medluna -d medluna -Fc > /tmp/medluna-ci.dump
docker compose exec -T db createdb -U medluna medluna_restore_test
trap 'docker compose exec -T db dropdb -U medluna medluna_restore_test; rm -f /tmp/medluna-ci.dump' EXIT
docker compose exec -T db pg_restore -U medluna -d medluna_restore_test --exit-on-error < /tmp/medluna-ci.dump
test "$before" = "$(sql medluna_restore_test "$query")"
test "$(sql medluna 'SELECT version_num FROM alembic_version')" = "$(sql medluna_restore_test 'SELECT version_num FROM alembic_version')"
echo "Populated synthetic database restore integrity passed"
wc -c /tmp/medluna-ci.dump
