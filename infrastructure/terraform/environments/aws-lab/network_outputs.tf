output "network_vpc_id" {
  description = "AWS Lab project VPC identifier."
  value       = module.network.vpc_id
}

output "network_vpc_cidr" {
  description = "AWS Lab project VPC CIDR."
  value       = module.network.vpc_cidr
}

output "network_public_subnet_ids" {
  description = "Public subnet identifiers."
  value       = module.network.public_subnet_ids
}

output "network_private_subnet_ids" {
  description = "Private subnet identifiers."
  value       = module.network.private_subnet_ids
}

output "network_public_subnet_cidrs" {
  description = "Public subnet address ranges."
  value       = module.network.public_subnet_cidrs
}

output "network_private_subnet_cidrs" {
  description = "Private subnet address ranges."
  value       = module.network.private_subnet_cidrs
}

output "network_public_route_table_id" {
  description = "Shared public route table identifier."
  value       = module.network.public_route_table_id
}

output "network_private_route_table_ids" {
  description = "Dedicated private route table identifiers."
  value       = module.network.private_route_table_ids
}

output "network_default_security_group_id" {
  description = "Restricted default security group identifier."
  value       = module.network.default_security_group_id
}
