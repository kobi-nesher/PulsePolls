variable "aws_region" {
  description = "AWS region where infrastructure will be provisioned"
  type        = string
}

variable "project" {
  description = "Short name for the project"
  type        = string
}

variable "environment" {
  description = "Deployment environment identifier"
  type        = string
}

variable "availability_zones" {
  description = "Optional list of availability zones to use. If empty the first two available zones are selected."
  type        = list(string)
}

variable "vpc_cidr" {
  description = "CIDR block for the dedicated VPC"
  type        = string
}

variable "public_subnet_cidrs" {
  description = "CIDR blocks for public subnets"
  type        = list(string)
}

variable "private_subnet_cidrs" {
  description = "CIDR blocks for private subnets"
  type        = list(string)
}

variable "enable_nat_gateway" {
  description = "Whether to provision a NAT gateway for private subnet egress"
  type        = bool
}

variable "cluster_version" {
  description = "Kubernetes version for the EKS control plane"
  type        = string
}

variable "node_desired_size" {
  description = "Desired number of worker nodes"
  type        = number
}

variable "node_min_size" {
  description = "Minimum number of worker nodes"
  type        = number
}

variable "node_max_size" {
  description = "Maximum number of worker nodes"
  type        = number
}

variable "node_instance_types" {
  description = "Instance types allowed in the node group"
  type        = list(string)
}

variable "node_volume_size" {
  description = "Size in GiB for the root EBS volume of each worker node"
  type        = number
}

variable "enable_argocd" {
  description = "Whether to deploy Argo CD via Helm"
  type        = bool
}

variable "argocd_namespace" {
  description = "Namespace where Argo CD will be installed"
  type        = string
}

variable "argocd_chart_version" {
  description = "Chart version for the Argo CD Helm release"
  type        = string
}

variable "argocd_admin_password_hash" {
  description = "Bcrypt hash of the initial Argo CD admin password"
  type        = string
  sensitive   = true

  validation {
    condition     = length(var.argocd_admin_password_hash) > 0
    error_message = "Provide a bcrypt hash for the Argo CD admin password."
  }
}

variable "enable_ingress_nginx" {
  description = "Whether to deploy the ingress-nginx controller via Helm"
  type        = bool
}

variable "ingress_nginx_namespace" {
  description = "Namespace for the ingress-nginx controller"
  type        = string
}

variable "ingress_nginx_chart_version" {
  description = "Chart version for the ingress-nginx Helm release"
  type        = string
}

variable "argocd_app_name" {
  description = "Name of the Argo CD application"
  type        = string
}

variable "argocd_app_destination_namespace" {
  description = "Namespace where the Argo CD application will deploy workloads"
  type        = string
}

variable "argocd_repo_url" {
  description = "Git repository URL containing the Helm chart"
  type        = string
}

variable "argocd_repo_revision" {
  description = "Git revision (branch, tag, commit) Argo CD should track"
  type        = string
}

variable "argocd_repo_path" {
  description = "Path within the repository where the Helm chart resides"
  type        = string
}

variable "additional_tags" {
  description = "Additional tags merged with the defaults"
  type        = map(string)
}
