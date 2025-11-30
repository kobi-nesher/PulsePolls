variable "name" {
  description = "Base name used for the EKS cluster and related resources"
  type        = string
}

variable "cluster_version" {
  description = "Desired Kubernetes version for the EKS control plane"
  type        = string
  default     = "1.29"
}

variable "cluster_subnet_ids" {
  description = "Subnets that the EKS control plane may use"
  type        = list(string)
}

variable "node_subnet_ids" {
  description = "Subnets assigned to the managed node group"
  type        = list(string)
}

variable "vpc_id" {
  description = "Identifier of the VPC hosting the cluster"
  type        = string
}

variable "desired_size" {
  description = "Desired size of the default node group"
  type        = number
  default     = 2
}

variable "min_size" {
  description = "Minimum size of the default node group"
  type        = number
  default     = 2
}

variable "max_size" {
  description = "Maximum size of the default node group"
  type        = number
  default     = 3
}

variable "instance_types" {
  description = "Instance types for the default node group"
  type        = list(string)
  default     = ["t3a.medium"]
}

variable "node_volume_size" {
  description = "Size in GiB allocated to the root volume of each worker node"
  type        = number
  default     = 25
}

variable "tags" {
  description = "Common tags applied to all resources"
  type        = map(string)
  default     = {}
}
