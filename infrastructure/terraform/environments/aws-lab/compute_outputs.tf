output "ec2_enabled" {
  description = "Whether EC2 provisioning is enabled."
  value       = var.enable_ec2
}

output "ec2_nodes" {
  description = "Kubernetes node identities and private networking."

  value = var.enable_ec2 ? tomap(module.ec2[0].nodes) : tomap({})
}

output "ec2_instance_ids" {
  description = "Instance identities for controlled start and stop."

  value = var.enable_ec2 ? tomap(module.ec2[0].instance_ids) : tomap({})
}

output "ec2_security_group_id" {
  description = "Dedicated Kubernetes node security group."

  value = var.enable_ec2 ? module.ec2_access[0].security_group_id : null
}

output "ec2_instance_profile_name" {
  description = "Dedicated Systems Manager instance profile."

  value = var.enable_ec2 ? module.ec2_access[0].instance_profile_name : null
}
