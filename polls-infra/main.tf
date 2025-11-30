provider "aws" {
  region = var.aws_region
}

locals {
  name_prefix = "${var.project}-${var.environment}"
  common_tags = {
    Project     = var.project
    Environment = var.environment
    ManagedBy   = "terraform"
  }
}

data "aws_availability_zones" "available" {}

module "vpc" {
  source = "./modules/vpc"

  name                 = local.name_prefix
  cidr                 = var.vpc_cidr
  availability_zones   = slice(data.aws_availability_zones.available.names, 0, 2)
  public_subnet_cidrs  = var.public_subnet_cidrs
  private_subnet_cidrs = var.private_subnet_cidrs
  enable_nat_gateway   = true

  tags = local.common_tags
}

module "eks" {
  source = "./modules/eks"

  name               = "${local.name_prefix}-eks"
  cluster_version    = var.cluster_version
  vpc_id             = module.vpc.vpc_id
  cluster_subnet_ids = module.vpc.public_subnet_ids
  node_subnet_ids    = module.vpc.private_subnet_ids
  instance_types     = var.node_instance_types
  desired_size       = var.node_desired_size
  min_size           = var.node_min_size
  max_size           = var.node_max_size

  tags = local.common_tags
}

# Ensure local kubeconfig is updated with the freshly created cluster
resource "null_resource" "update_kubeconfig" {
  triggers = {
    cluster_endpoint = module.eks.cluster_endpoint
    cluster_name     = module.eks.cluster_name
    aws_region       = var.aws_region
  }

  provisioner "local-exec" {
    command = "aws eks update-kubeconfig --region ${self.triggers.aws_region} --name ${self.triggers.cluster_name}"
  }

  depends_on = [module.eks]
}

# This resource is a workaround to address a known issue where destroying an EKS
# cluster can fail if associated Load Balancers are still being cleaned up.
# It introduces a delay during the destroy process to allow AWS time to remove
# the NLB created by the ingress controller before Terraform tries to delete the subnets.
resource "null_resource" "wait_for_lb_cleanup" {
  triggers = {
    cluster_name = module.eks.cluster_name
  }

  provisioner "local-exec" {
    when    = destroy
    command = "sleep 60"
  }
}
