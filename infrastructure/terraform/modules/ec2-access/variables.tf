variable "name_prefix" {
  description = "Dedicated laboratory resource name prefix."
  type        = string

  validation {
    condition = can(regex(
      "^[a-z0-9][a-z0-9-]{2,39}$",
      var.name_prefix
    ))
    error_message = "Invalid laboratory resource name prefix."
  }
}

variable "vpc_id" {
  description = "Approved Kubernetes laboratory VPC."
  type        = string

  validation {
    condition     = can(regex("^vpc-[0-9a-f]+$", var.vpc_id))
    error_message = "A valid VPC ID is required."
  }
}

variable "tags" {
  description = "Common infrastructure tags."
  type        = map(string)
  default     = {}
}
