output "ansible_transfer_enabled" {
  description = "Whether the dedicated Ansible transfer bucket is enabled."
  value       = var.enable_ansible_transfer
}

output "ansible_transfer_bucket_name" {
  description = "Dedicated transfer bucket name when enabled."
  value       = one(module.ansible_transfer[*].bucket_name)
}

output "ansible_transfer_bucket_arn" {
  description = "Dedicated transfer bucket ARN when enabled."
  value       = one(module.ansible_transfer[*].bucket_arn)
}
