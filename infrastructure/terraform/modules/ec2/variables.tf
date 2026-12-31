variable "ami_id" {
  description = "Approved immutable EC2 AMI ID."
  type        = string

  validation {
    condition     = can(regex("^ami-[0-9a-f]+$", var.ami_id))
    error_message = "A valid AMI ID is required."
  }
}

variable "nodes" {
  description = "Cost-controlled Kubernetes node definitions."

  type = map(object({
    role            = string
    instance_type   = string
    subnet_id       = string
    root_volume_gib = number
  }))

  validation {
    condition = (
      length(var.nodes) >= 1 &&
      length(var.nodes) <= 3
    )
    error_message = "The laboratory supports one to three nodes."
  }

  validation {
    condition = alltrue([
      for name, node in var.nodes :
      contains(["control-plane", "worker"], node.role)
    ])
    error_message = "Invalid Kubernetes node role."
  }

  validation {
    condition = alltrue([
      for name, node in var.nodes :
      contains(
        ["t3.medium", "t3.large", "t3.xlarge"],
        node.instance_type
      )
    ])
    error_message = "Unapproved instance type."
  }

  validation {
    condition = alltrue([
      for name, node in var.nodes :
      node.root_volume_gib >= 20 &&
      node.root_volume_gib <= 40 &&
      floor(node.root_volume_gib) == node.root_volume_gib
    ])
    error_message = "Root volume must be between 20 and 40 GiB."
  }

  validation {
    condition = alltrue([
      for name, node in var.nodes :
      can(regex("^subnet-[0-9a-f]+$", node.subnet_id))
    ])
    error_message = "Valid subnet IDs are required."
  }
}

variable "security_group_ids" {
  description = "Approved laboratory security groups."
  type        = set(string)

  validation {
    condition = (
      length(var.security_group_ids) > 0 &&
      alltrue([
        for id in var.security_group_ids :
        can(regex("^sg-[0-9a-f]+$", id))
      ])
    )
    error_message = "At least one valid security group is required."
  }
}

variable "iam_instance_profile_name" {
  description = "Dedicated Systems Manager instance profile."
  type        = string

  validation {
    condition     = length(trimspace(var.iam_instance_profile_name)) > 0
    error_message = "An IAM instance profile is required."
  }
}

variable "tags" {
  description = "Common infrastructure tags."
  type        = map(string)
  default     = {}
}
