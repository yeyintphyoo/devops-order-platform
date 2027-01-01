variable "enable_ansible_transfer" {
  description = "Explicitly authorize creation of the dedicated transfer bucket."
  type        = bool
  default     = false
  nullable    = false
}

variable "ansible_transfer_bucket_name" {
  description = "Explicit name for the dedicated Ansible transfer bucket."
  type        = string
  default     = null

  validation {
    condition = var.enable_ansible_transfer ? (
      can(regex("^devops-order-platform-ansible-transfer-[a-z0-9]{8,24}$", var.ansible_transfer_bucket_name))
    ) : var.ansible_transfer_bucket_name == null

    error_message = "An enabled transfer bucket requires an approved name; a disabled bucket requires null."
  }
}
