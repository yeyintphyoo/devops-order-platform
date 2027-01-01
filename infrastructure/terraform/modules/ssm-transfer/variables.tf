variable "bucket_name" {
  description = "Dedicated, globally unique Ansible SSM transfer bucket name."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^devops-order-platform-ansible-transfer-[a-z0-9]{8,24}$", var.bucket_name))
    error_message = "Use the dedicated Ansible transfer bucket naming convention."
  }
}

variable "tags" {
  description = "Additional resource tags."
  type        = map(string)
  default     = {}
}
