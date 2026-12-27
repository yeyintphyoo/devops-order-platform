variable "expected_account_id" {
  description = "Explicitly authorized AWS account ID."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "The authorized AWS account ID must contain exactly 12 digits."
  }
}

variable "aws_region" {
  description = "Approved AWS lab deployment region."
  type        = string
  default     = "eu-north-1"
  nullable    = false

  validation {
    condition     = var.aws_region == "eu-north-1"
    error_message = "Only eu-north-1 is authorized for the AWS lab."
  }
}

variable "aws_profile" {
  description = "Optional local AWS SSO profile. Null uses the default credential chain."
  type        = string
  default     = null
}

variable "state_bucket_name" {
  description = "Globally unique Terraform state bucket name."
  type        = string
  nullable    = false

  validation {
    condition = can(regex(
      "^devops-order-platform-tfstate-[0-9a-f]{16}$",
      var.state_bucket_name
    ))
    error_message = "The state bucket name must follow the approved naming convention."
  }
}
