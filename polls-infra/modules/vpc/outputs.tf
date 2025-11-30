output "vpc_id" {
  description = "Identifier of the created VPC"
  value       = aws_vpc.this.id
}

output "vpc_cidr" {
  description = "CIDR block associated with the VPC"
  value       = aws_vpc.this.cidr_block
}

output "private_subnet_ids" {
  description = "List of private subnet identifiers"
  value       = values(aws_subnet.private)[*].id
}

output "public_subnet_ids" {
  description = "List of public subnet identifiers"
  value       = values(aws_subnet.public)[*].id
}

output "private_subnet_cidrs" {
  description = "List of private subnet CIDR blocks"
  value       = values(aws_subnet.private)[*].cidr_block
}

output "public_subnet_cidrs" {
  description = "List of public subnet CIDR blocks"
  value       = values(aws_subnet.public)[*].cidr_block
}
