#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose -f docker/compose.yaml exec -T postgres pg_dump -U intelliops --clean --if-exists intelliops > "backup-$(date +%F-%H%M).sql"
# Restore: docker compose -f docker/compose.yaml exec -T postgres psql -U intelliops intelliops < FILE.sql
