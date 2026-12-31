variable "enable_ec2" {
  description = "Authorize initial EC2 provisioning. Not a start/stop switch."
  type        = bool
  default     = false
  nullable    = false
}

variable "ec2_ami_id" {
  description = "Explicitly approved Canonical Ubuntu 24.04 AMD64 AMI."
  type        = string
  default     = null

  validation {
    condition = (
      var.ec2_ami_id == null ?
      !var.enable_ec2 :
      can(regex("^ami-([0-9a-f]{8}|[0-9a-f]{17})$", var.ec2_ami_id))
    )

    error_message = "EC2 provisioning requires a valid approved AMI ID."
  }
}
