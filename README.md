# PulsePolls Platform

Cloud-native polling platform delivering real-time voting with end-to-end DevOps tooling: Vue 3 + Flask app, Helm packaging, Argo CD GitOps, and Terraform-managed AWS infrastructure.

![End-to-End Flow](Diagrams_And_Dashboards/Polls-Flow.png)

## Repository Layout
- `polls-app` - Full-stack application (Flask API, Vue SPA, MongoDB) with Docker Compose and Jenkinsfile.
- `polls-helm` - Production-ready Helm chart wrapping the frontend, API, MongoDB, ingress, and secrets.
- `polls-app-of-apps` - Argo CD app-of-apps GitOps repo orchestrating infrastructure and workloads.
- `polls-infra` - Terraform stack for AWS VPC, EKS, ingress-nginx, and Argo CD bootstrap.
- `Diagrams_And_Dashboards` - Architecture diagrams and operational dashboards used below.

## Platform Capabilities
- Real-time poll creation and live results with duplicate-vote protection and admin controls.
- Containerized development workflow with health checks, Prometheus metrics, JSON logging, and MongoDB persistence.
- Jenkins-driven CI/CD building Docker images and updating Helm values for deployment.
- Kubernetes-first packaging with ingress, secrets management, autoscaling-friendly deployments, and ServiceMonitors.
- GitOps reconciliation via Argo CD for both platform services and the polls application.
- Observability out of the box: Prometheus/Grafana for SLOs and EFK for structured API logs.

## Architecture & Topology
![Cloud Infrastructure](Diagrams_And_Dashboards/Infra.drawio.png)
![Kubernetes Topology](Diagrams_And_Dashboards/k8s.png)
![Local Docker Compose Stack](Diagrams_And_Dashboards/Polls-Docker-Compose.drawio.png)

## Run Locally (`polls-app`)
1. `cd polls-app` and copy env: `cp .env.example .env` (adjust secrets/ports as needed).
2. Build and start: `docker compose up -d --build`.
3. Access: frontend `http://localhost`, API `http://localhost/api`, health `http://localhost/api/health`.
4. Smoke test:
   ```bash
   curl -X POST http://localhost/api/polls \
     -H 'Content-Type: application/json' \
     -d '{"question":"First poll?","options":["A","B","C"],"is_public":true}'
   ```
5. Stop/cleanup: `docker compose down` (add `-v` to drop MongoDB data).

## Kubernetes Delivery
**Helm chart (`polls-helm`)**
- Configure images, ingress host, MongoDB storage, and admin password in `values.yaml`.
- Install/upgrade:
  ```bash
  helm upgrade --install polls ./polls-helm \
    --namespace polls-app --create-namespace \
    -f values.yaml
  ```

**GitOps (`polls-app-of-apps`)**
- Register the repo with Argo CD, then bootstrap:
  ```bash
  kubectl apply -f infra-parent.yaml
  kubectl apply -f applications-parent.yaml
  ```
- Argo CD keeps infrastructure and workloads synced; use the dashboards below to verify health.

## Infrastructure as Code (`polls-infra`)
- Provisions AWS VPC/subnets, EKS cluster, and bootstrap Helm releases (ingress-nginx, Argo CD).
- Typical workflow:
  ```bash
  cd polls-infra
  terraform init
  terraform plan -var-file=example.tfvars
  terraform apply -var-file=example.tfvars
  ```
- Customize CIDRs, node groups, ingress settings, and Argo CD admin password via tfvars.

## Observability & Operations
- API exposes `/metrics`; Prometheus scrapes via ServiceMonitor and Grafana surfaces application dashboards.
- Fluent Bit -> Elasticsearch -> Kibana captures structured HTTP logs for troubleshooting.
- Argo CD UI tracks sync/health for platform and app releases.

![Argo CD Applications](Diagrams_And_Dashboards/argocd-dashboard-1.png)
![Argo CD Sync Detail](Diagrams_And_Dashboards/argocd-dashboard-2.png)
![Application Monitoring](Diagrams_And_Dashboards/monitoring-app.png)
![Cluster Monitoring](Diagrams_And_Dashboards/monitoring-cluster-data.png)
![Logging Dashboard](Diagrams_And_Dashboards/logging-dashboard.png)
