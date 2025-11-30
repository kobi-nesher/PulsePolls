output "cluster_name" {
  description = "Name of the EKS cluster"
  value       = aws_eks_cluster.this.name
}

output "cluster_endpoint" {
  description = "API server endpoint of the EKS cluster"
  value       = aws_eks_cluster.this.endpoint
}

output "cluster_certificate_authority_data" {
  description = "Base64 encoded certificate authority data for the cluster"
  value       = aws_eks_cluster.this.certificate_authority[0].data
}

output "cluster_security_group_id" {
  description = "Security group protecting the control plane"
  value       = aws_security_group.cluster.id
}

output "node_security_group_id" {
  description = "Security group assigned to worker nodes"
  value       = aws_security_group.nodes.id
}

output "node_role_arn" {
  description = "IAM role used by the managed node group"
  value       = aws_iam_role.nodes.arn
}
