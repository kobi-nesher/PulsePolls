output "vpc_id" {
  description = "Identifier of the provisioned VPC"
  value       = module.vpc.vpc_id
}

output "private_subnet_ids" {
  description = "Private subnets used by the EKS worker nodes"
  value       = module.vpc.private_subnet_ids
}

output "eks_cluster_name" {
  description = "Name of the created EKS cluster"
  value       = module.eks.cluster_name
}

output "eks_cluster_endpoint" {
  description = "Endpoint URL for the EKS control plane"
  value       = module.eks.cluster_endpoint
}

output "eks_cluster_security_group_id" {
  description = "Security group protecting the EKS control plane"
  value       = module.eks.cluster_security_group_id
}

output "eks_node_security_group_id" {
  description = "Security group assigned to the worker nodes"
  value       = module.eks.node_security_group_id
}

output "ingress_static_ip" {
  description = "Static Elastic IP for the Ingress NLB"
  value       = local.ingress_nginx_enabled ? data.aws_eip.ingress_nlb[0].public_ip : null
}

output "ingress_eip_allocation_id" {
  description = "Allocation ID of the Elastic IP for the Ingress NLB"
  value       = local.ingress_nginx_enabled ? data.aws_eip.ingress_nlb[0].id : null
}

output "dns_setup_instructions" {
  description = "Instructions for setting up DNS with A record"
  value       = local.ingress_nginx_enabled ? "Configure A record: polls.ddns.net -> ${data.aws_eip.ingress_nlb[0].public_ip}" : "Ingress not enabled"
}
