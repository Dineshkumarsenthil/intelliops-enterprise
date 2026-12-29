#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f docker/.env ] && { echo "docker/.env already exists"; exit 0; }
umask 077
for k in DB_PASSWORD JWT_SECRET GRAFANA_PASSWORD; do echo "$k=$(openssl rand -hex 32)"; done > docker/.env
