# IntelliOps Enterprise 2.0 (starter)

Five FastAPI services with PostgreSQL, Redis and Nginx. Payments are simulated.

## Run with Docker Compose
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt && pytest -q
    ./scripts/init-env.sh
    docker compose -f docker/compose.yaml up -d --build
    curl http://localhost:8080/api/auth/health

API calls: register and login at /api/auth/, then send `Authorization: Bearer <token>`.
Create a product (/api/catalog/products), set stock (PUT /api/inventory/stock), then order (/api/order/orders).
Prometheus: localhost:9090. Grafana: localhost:3000 (password in docker/.env).

## Run on Kind
Needs kind, kubectl, helm and terraform. Build with Compose first, then `./scripts/deploy-kind.sh`.
Access: `kubectl -n intelliops port-forward svc/auth 8001:8000`
HPA needs metrics-server installed.

## Argo CD
Install Argo CD, set repoURL in argocd/application.yaml, then apply it.

## Not included yet
Loki, OpenTelemetry, Jaeger, Alertmanager, SonarQube, Checkov, Ingress, Network Policies,
blue-green and canary, image registry, database migrations, user roles, AWS migration.
Any logged-in user can change products and stock. Local learning use only.
