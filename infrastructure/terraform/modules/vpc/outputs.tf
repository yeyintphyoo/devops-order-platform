output "vpc_id" {
  description = "Project VPC identifier."
  value       = aws_vpc.this.id
}

output "vpc_cidr" {
  description = "Project VPC CIDR."
  value       = aws_vpc.this.cidr_block
}

output "public_subnet_ids" {
  description = "Public subnet identifiers keyed by AZ label."
  value       = { for key, subnet in aws_subnet.public : key => subnet.id }
}

output "private_subnet_ids" {
  description = "Private subnet identifiers keyed by AZ label."
  value       = { for key, subnet in aws_subnet.private : key => subnet.id }
}

output "public_subnet_cidrs" {
  description = "Public subnet CIDRs."
  value       = { for key, subnet in aws_subnet.public : key => subnet.cidr_block }
}

output "private_subnet_cidrs" {
  description = "Private subnet CIDRs."
  value       = { for key, subnet in aws_subnet.private : key => subnet.cidr_block }
}

output "public_route_table_id" {
  description = "Shared public route table."
  value       = aws_route_table.public.id
}

output "private_route_table_ids" {
  description = "Dedicated private route tables."
  value       = { for key, table in aws_route_table.private : key => table.id }
}

output "internet_gateway_id" {
  description = "VPC internet gateway identifier."
  value       = aws_internet_gateway.this.id
}

output "default_security_group_id" {
  description = "Restricted default security group."
  value       = aws_default_security_group.restricted.id
}
