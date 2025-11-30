# Example overrides for the polls-infra Terraform stack.
# Copy this file and adjust values for your environment.

aws_region = "ap-south-1"
project    = "polls"
environment = "dev"

availability_zones   = []
vpc_cidr             = "10.20.0.0/16"
public_subnet_cidrs  = ["10.20.0.0/24", "10.20.1.0/24"]
private_subnet_cidrs = ["10.20.10.0/24", "10.20.11.0/24"]

enable_nat_gateway = true
cluster_version    = "1.29"

node_desired_size   = 3
node_min_size       = 2
node_max_size       = 4
node_instance_types = ["t3a.medium"]
node_volume_size    = 25

enable_argocd              = true
argocd_namespace           = "argocd"
argocd_chart_version       = "7.8.3"
# bcrypt hash of the desired admin password (replace before use)
argocd_admin_password_hash = "$2y$12$w71K06rfS95TYlvf8MQvnOPCZaWLztRzWl3gOkOQuyhW9Up2K4TjC"

enable_ingress_nginx        = true
ingress_nginx_namespace     = "ingress-nginx"
ingress_nginx_chart_version = "4.11.2"

argocd_app_name                  = "polls"
argocd_app_destination_namespace = "polls-app"
argocd_repo_url                  = "git@github.com:kobi-nesher/polls-app-of-apps.git"
argocd_repo_revision             = "main"
argocd_repo_path                 = "."

additional_tags = {}
