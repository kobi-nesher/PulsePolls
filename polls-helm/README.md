# Polls Helm Chart

Helm chart for the **polls** application stack – a MongoDB replica set,
Flask API (Gunicorn), and Vue SPA frontend. The chart is consumed by the
GitOps repo [`polls-app-of-apps`](https://github.com/kobi-nesher/polls-app-of-apps)
and can also be installed manually with Helm.

## Architecture

- **MongoDB** – stateful set with optional persistent volumes. Defaults to
  the MongoDB Community Operator manifest embedded in the chart.
- **API** – `Deployment` running the Flask/Gunicorn container with autoscalable
  replica count and configurable resources/secrets.
- **Frontend** – `Deployment` hosting the static Vue app behind Nginx.
- **Ingress** – exposes the frontend via ingress-nginx (provided externally).
- **Secrets** – admin credential for the API and optional MongoDB admin password.

## Prerequisites

- Kubernetes **1.23+**
- Helm **3.10+**
- Ingress controller (chart assumes `ingress-nginx` class/namespace)
- StorageClass capable of provisioning PersistentVolumes (for MongoDB)

## Contents

```
Chart.yaml
values.yaml
templates/
  admin-secret.yaml
  api-deployment.yaml
  api-service.yaml
  frontend-configmap.yaml
  frontend-deployment.yaml
  frontend-ingress.yaml
  frontend-service.yaml
  mongodb.yaml
  mongodb-secret.yaml
  mongodb-admin-password.yaml
  NOTES.txt
```

## Key values

| Value | Description |
|-------|-------------|
| `namespace` | Namespace to deploy into (used for resource names/labels). |
| `imagePullSecrets` | List of secrets that allow access to private registries. |
| `backend.image` | Container image/tag for the Flask API. |
| `backend.replicas` / `resources` | Scale & resource requests/limits for the API. |
| `backend.adminPassword` | Admin password used by protected API endpoints (base64 encoded in secret). |
| `frontend.image` | Container image/tag for the Vue app. |
| `frontend.ingress.host` | Hostname served by ingress-nginx. |
| `mongodb.enabled` | Toggle MongoDB installation (defaults to true). |
| `mongodbAdminPassword` | Password injected into the MongoDB admin user. |
| `mongodbStorage.*` | Storage size, StorageClass and retention options. |

See `values.yaml` for the full schema and inline comments.

## Installation

1. Copy `values.yaml` and adjust for your environment (images, passwords,
   storage settings, ingress host, pull secrets, etc.).

2. Deploy with Helm:

   ```bash
   helm upgrade --install polls ./polls-helm \
     --namespace polls-app \
     --create-namespace \
     -f values.yaml
   ```

3. Verify:

   ```bash
   kubectl get pods -n polls-app
   kubectl get ingress -n polls-app
   ```

## Upgrades

To roll out a new backend/frontend image or chart change:

```bash
helm upgrade polls ./polls-helm \
  --namespace polls-app \
  -f values.yaml
```

Helm will perform rolling updates for the deployments and MongoDB operator.

## Uninstall

```bash
helm uninstall polls --namespace polls-app
```

- Setting `mongodbStorage.retainOnDelete=true` allows persistent volumes to
  survive uninstalls (default is `true`).
- Secrets and config maps created by the chart are removed automatically.

## Using with Argo CD / GitOps

The GitOps repo references this chart with:

```yaml
source:
  repoURL: git@github.com:kobi-nesher/polls-helm.git
  targetRevision: HEAD
  path: .
```

Updating `values.yaml` or templates in this repo and pushing to `main`
triggers Argo CD (and the Jenkins pipeline) to reconcile the cluster.

## Observability integration

- The API exposes `/metrics`; a `ServiceMonitor` is installed by the GitOps
  repo so Prometheus scrapes the service automatically.
- Structured request logs (JSON with `event:http_request`) are emitted by
  the backend and collected by Fluent Bit → Elasticsearch → Kibana.

## Notes

- Ingress is defined but the ingress controller (and TLS) are managed outside
  this chart.
- MongoDB defaults to a single replica. For production increase `replicaCount`,
  tune resources, and enable TLS/auth as required.
- Use `kubectl get svc -n ingress-nginx ingress-nginx-controller` to fetch the
  load balancer address used by the ingress host.
