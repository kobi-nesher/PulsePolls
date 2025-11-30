locals {
  argocd_enabled        = var.enable_argocd
  ingress_nginx_enabled = var.enable_ingress_nginx
}

resource "kubernetes_namespace" "argocd" {
  count = local.argocd_enabled ? 1 : 0

  metadata {
    name = var.argocd_namespace
    labels = {
      "app.kubernetes.io/name"       = "argocd"
      "app.kubernetes.io/managed-by" = "terraform"
    }
  }

  depends_on = [module.eks]
}

resource "time_static" "argocd_admin_password_mtime" {
  count = local.argocd_enabled ? 1 : 0
}

resource "tls_private_key" "argocd_server" {
  count     = local.argocd_enabled ? 1 : 0
  algorithm = "RSA"
  rsa_bits  = 2048
}

resource "tls_self_signed_cert" "argocd_server" {
  count = local.argocd_enabled ? 1 : 0

  private_key_pem = tls_private_key.argocd_server[0].private_key_pem

  subject {
    common_name = "argocd-server"
  }

  validity_period_hours = 8760
  allowed_uses = [
    "key_encipherment",
    "digital_signature",
    "server_auth"
  ]
}

resource "random_password" "argocd_server_secret" {
  count  = local.argocd_enabled ? 1 : 0
  length = 32

  keepers = {
    cluster = module.eks.cluster_name
  }
}

data "aws_secretsmanager_secret_version" "argocd_repo_key" {
  # Use the name you gave the secret in AWS Secrets Manager
  secret_id = "polls/prod/argocd_repo_private_key"
}

locals {
  argocd_repo_private_key = jsondecode(data.aws_secretsmanager_secret_version.argocd_repo_key.secret_string)["sshPrivateKey"]
}

resource "kubernetes_secret" "argocd_admin" {
  count = local.argocd_enabled ? 1 : 0

  metadata {
    name      = "argocd-secret"
    namespace = var.argocd_namespace
    labels = {
      "app.kubernetes.io/name"       = "argocd"
      "app.kubernetes.io/managed-by" = "terraform"
    }
  }

  data = {
    "admin.password"        = var.argocd_admin_password_hash
    "admin.passwordMtime"   = time_static.argocd_admin_password_mtime[0].rfc3339
    "server.secretkey"      = random_password.argocd_server_secret[0].result
    "server.secretkeyMtime" = time_static.argocd_admin_password_mtime[0].rfc3339
    "tls.crt"               = tls_self_signed_cert.argocd_server[0].cert_pem
    "tls.key"               = tls_private_key.argocd_server[0].private_key_pem
  }

  type                           = "Opaque"
  wait_for_service_account_token = false

  depends_on = [kubernetes_namespace.argocd]
}

resource "helm_release" "argocd" {
  count = local.argocd_enabled ? 1 : 0

  name       = "argocd"
  repository = "https://argoproj.github.io/argo-helm"
  chart      = "argo-cd"
  version    = var.argocd_chart_version
  namespace  = var.argocd_namespace

  wait            = true
  timeout         = 600 # Reverted to standard timeout
  cleanup_on_fail = true

  values = [
    yamlencode({
      configs = {
        repositories = {
          "app-of-apps" = {
            name          = "app-of-apps"
            url           = var.argocd_repo_url
            sshPrivateKey = local.argocd_repo_private_key
          }
          "polls-helm" = {
            name          = "polls-helm"
            url           = "git@github.com:kobi-nesher/polls-helm.git"
            sshPrivateKey = local.argocd_repo_private_key
          }
        }
        secret = {
          createSecret = false
        }
        ssh = {
          knownHosts = trimspace(<<-EOT
github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl
EOT
          )
        }
      },
      server = {
        service = {
          type = "LoadBalancer"
        }
      }
    })
  ]

  depends_on = [
    kubernetes_secret.argocd_admin,
    module.eks
  ]
}

resource "kubernetes_namespace" "ingress_nginx" {
  count = local.ingress_nginx_enabled ? 1 : 0

  metadata {
    name = var.ingress_nginx_namespace
    labels = {
      "app.kubernetes.io/name"       = "ingress-nginx"
      "app.kubernetes.io/managed-by" = "terraform"
    }
  }

  depends_on = [module.eks]
}

# Use existing Elastic IP for NLB (static IP for ingress)
# EIP created manually: 13.235.151.196 (eipalloc-05b9997d0fb09c0fa)
data "aws_eip" "ingress_nlb" {
  count = local.ingress_nginx_enabled ? 1 : 0
  id    = "eipalloc-05b9997d0fb09c0fa"
}

resource "helm_release" "ingress_nginx" {
  count = local.ingress_nginx_enabled ? 1 : 0

  name       = "ingress-nginx"
  repository = "https://kubernetes.github.io/ingress-nginx"
  chart      = "ingress-nginx"
  version    = var.ingress_nginx_chart_version
  namespace  = var.ingress_nginx_namespace

  wait            = true
  timeout         = 600
  cleanup_on_fail = true

  values = [
    yamlencode({
      controller = {
        service = {
          type = "LoadBalancer"
          annotations = {
            "service.beta.kubernetes.io/aws-load-balancer-type"            = "nlb"
            "service.beta.kubernetes.io/aws-load-balancer-eip-allocations" = data.aws_eip.ingress_nlb[0].id
            "service.beta.kubernetes.io/aws-load-balancer-scheme"          = "internet-facing"
            "service.beta.kubernetes.io/aws-load-balancer-subnets"         = module.vpc.public_subnet_ids[0]
          }
        }
      }
    })
  ]

  depends_on = [
    kubernetes_namespace.ingress_nginx,
    module.eks
  ]
}

resource "time_sleep" "wait_for_argocd_crds" {
  count = local.argocd_enabled ? 1 : 0

  create_duration = "30s"

  depends_on = [
    helm_release.argocd
  ]
}

resource "helm_release" "argocd_applications" {
  count = local.argocd_enabled ? 1 : 0

  name       = "${var.argocd_app_name}-bundle"
  repository = "https://argoproj.github.io/argo-helm"
  chart      = "argocd-apps"
  namespace  = var.argocd_namespace

  wait            = true
  timeout         = 300
  cleanup_on_fail = true

  values = [
    yamlencode({
      applications = {
        (var.argocd_app_name) = {
          name      = var.argocd_app_name
          namespace = var.argocd_namespace
          project   = "default"
          annotations = {
            "argocd.argoproj.io/sync-options" = "Finalizer=background"
          }
          source = {
            repoURL        = var.argocd_repo_url
            targetRevision = var.argocd_repo_revision
            path           = var.argocd_repo_path
          }
          destination = {
            server    = "https://kubernetes.default.svc"
            namespace = var.argocd_app_destination_namespace
          }
          syncPolicy = {
            automated = {
              prune    = true
              selfHeal = true
            }
            syncOptions = [
              "CreateNamespace=true",
              "ServerSideApply=true",
              "Replace=true"
            ]
          }
        }
      }
    })
  ]

  depends_on = [
    helm_release.argocd,
    time_sleep.wait_for_argocd_crds
  ]
}

resource "null_resource" "cleanup_argocd_applications" {
  count = local.argocd_enabled ? 1 : 0

  triggers = {
    cluster_name     = module.eks.cluster_name
    aws_region       = var.aws_region
    argocd_namespace = var.argocd_namespace
    argocd_app_name  = var.argocd_app_name
  }

  provisioner "local-exec" {
    when    = destroy
    command = <<-EOT
      aws eks update-kubeconfig --name ${self.triggers.cluster_name} --region ${self.triggers.aws_region}
      NAMESPACE=${self.triggers.argocd_namespace}
      kubectl get applications.argoproj.io -n "$${NAMESPACE}" -o name 2>/dev/null | while read -r app; do
        kubectl patch "$${app}" -n "$${NAMESPACE}" -p '{"metadata":{"finalizers":[]}}' --type=merge >/dev/null 2>&1 || true
      done
      kubectl delete applications.argoproj.io -n "$${NAMESPACE}" --all --ignore-not-found=true || true
      kubectl delete applicationsets.argoproj.io -n "$${NAMESPACE}" --all --ignore-not-found=true || true
      kubectl delete appprojects.argoproj.io -n "$${NAMESPACE}" --all --ignore-not-found=true || true
    EOT
  }

  depends_on = [
    helm_release.argocd_applications
  ]
}
