# polls-app-of-apps

GitOps repository that drives the **polls** demonstration environment.  
Argo CD reconciles everything in this repo and keeps the Kubernetes cluster
up‑to‑date with the desired state.

## Repository layout

| Path | Purpose |
|------|---------|
| `infra/` | Argo CD `Application` manifests for cluster level services (cert-manager, external-secrets operator, Prometheus stack, and the logging stack built from Elasticsearch, Fluent Bit, and Kibana). |
| `infra/logging/` | Sub‑applications that compose the logging namespace. Each component is deployed from the upstream Helm chart with environment specific values. |
| `applications/` | Workload level applications. At the moment `polls-app-stack.yaml` installs the application Helm chart from [`kobi-nesher/polls-helm`](https://github.com/kobi-nesher/polls-helm). |
| `manifests/` | Additional cluster objects that are not shipped as charts (for example extra Prometheus configuration or ServiceMonitors). |
| `infra-parent.yaml` / `applications-parent.yaml` | “Parent” Argo CD apps that point at the directories above. Applying these two manifests to Argo CD bootstraps the whole environment. |

## Prerequisites

- A Kubernetes cluster (the manifests assume a namespace called `argocd` already exists and runs Argo CD).
- Argo CD v2.0+ with the ability to pull from this repository via SSH (`git@github.com:kobi-nesher/polls-app-of-apps.git`). Configure a read‑only deploy key if required.
- Cluster level credentials that can create namespaces, CRDs, and persistent volumes.

## Bootstrapping

1. **Register the repo with Argo CD**

   ```bash
   argocd repo add git@github.com:kobi-nesher/polls-app-of-apps.git \
     --ssh-private-key-path ~/.ssh/id_ed25519
   ```

2. **Apply the infrastructure parent**  
   This parent application creates the logging stack, Prometheus, cert-manager, and the external-secrets operator.

   ```bash
   kubectl apply -f infra-parent.yaml
   ```

   The child apps are configured with `automated` sync, so Argo CD will begin installing everything in the `infra/` directory. Wait for the `logging`, `prometheus-stack`, `cert-manager`, and `external-secrets-operator` applications to reach a `Synced/Healthy` status before proceeding.

3. **Apply the workload parent**

   ```bash
   kubectl apply -f applications-parent.yaml
   ```

   This deploys the polls Helm release into the `polls-app` namespace using the chart from the `polls-helm` repository.

4. **Optional – extra manifests**  
   Place environment specific resources under `manifests/` (for example ServiceMonitors) and manage them through Argo CD like any other folder.

## Observability

- **Metrics** – The `infra/prometheus-stack.yaml` application installs Prometheus, Grafana and Alertmanager. The polls Helm chart exposes a ServiceMonitor so the application metrics appear automatically.
- **Logging** – Fluent Bit tails `kube.*` logs, enriches them with Kubernetes metadata, and ships to the single node Elasticsearch deployment. Kibana (exposed inside the `logging` namespace) lets you explore logs with queries such as

  ```text
  kubernetes.namespace_name.keyword:"polls-app"
  AND event.keyword:"http_request"
  AND NOT path.keyword:"/metrics"
  ```

  to focus on API requests emitted by the polls backend.

### Port-forward quick reference

Access services inside the cluster without exposing them publicly:

```bash
# Prometheus UI
kubectl -n monitoring port-forward svc/prometheus-stack-kube-prom-prometheus 9090:9090

# Grafana
kubectl -n monitoring port-forward svc/prometheus-stack-grafana 3000:3000

# Kibana
kubectl -n logging port-forward svc/kibana-kibana 5601:5601

# Elasticsearch (use alternate local port if 9200 is busy)
kubectl -n logging port-forward svc/elasticsearch-master 9200:9200
```

Once the tunnel is running, browse to the local port (for example
<http://localhost:5601> for Kibana). Stop the port-forward with `Ctrl+C`.

## Deployment workflow

- The polls application lives in [`kobi-nesher/polls-app`](https://github.com/kobi-nesher/polls-app).
- CI builds new container images and pushes Helm values into [`kobi-nesher/polls-helm`](https://github.com/kobi-nesher/polls-helm).
- This GitOps repo points at those two sources. When new commits are pushed, Argo CD notices the change and reconciles automatically (thanks to the `automated` sync policy).

## Maintenance notes

- All Argo CD applications in this repo avoid manual finalizers so `terraform destroy` or namespace deletion is clean.
- Elasticsearch runs as a single replica (yellow health is expected). For production adjust `replicas`, storage, and security settings.
- Logging and monitoring namespaces request persistent volumes; the cluster must provide a default storage class.

Feel free to tailor the values files or add more applications to the `infra/` and `applications/` directories as the environment grows. Updates are picked up automatically by Argo CD once merged into `main`.
