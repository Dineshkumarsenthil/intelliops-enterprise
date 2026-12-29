#!/usr/bin/env bash
# Run init-env.sh and Docker Compose build first
set -euo pipefail
cd "$(dirname "$0")/.."
source docker/.env
kind get clusters | grep -qx intelliops || kind create cluster --name intelliops
K="kubectl --context kind-intelliops -n intelliops"
(cd terraform/local && terraform init && terraform apply)
for s in auth catalog order inventory payment; do kind load docker-image intelliops/$s:local --name intelliops; done
$K create secret generic app-secrets \
  --from-literal=DB_PASSWORD="$DB_PASSWORD" --from-literal=JWT_SECRET="$JWT_SECRET" \
  --from-literal=DATABASE_URL="postgresql+psycopg://intelliops:$DB_PASSWORD@postgres:5432/intelliops" \
  --dry-run=client -o yaml | $K apply -f -
$K apply -f kubernetes/data.yaml
helm upgrade --install intelliops helm/intelliops --kube-context kind-intelliops -n intelliops
