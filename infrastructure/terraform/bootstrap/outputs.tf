output "account_verified" {
  description = "Whether the authenticated AWS account is authorized."
  value       = data.aws_caller_identity.current.account_id == var.expected_account_id
}

output "role_verified" {
  description = "Whether authentication uses an assumed role."
  value = startswith(
    data.aws_caller_identity.current.arn,
    "arn:aws:sts::${var.expected_account_id}:assumed-role/"
  )
}

output "region_verified" {
  description = "Whether the configured region is authorized."
  value       = data.aws_region.current.region == var.aws_region
}

output "state_bucket_name" {
  description = "Approved Terraform remote state bucket."
  value       = aws_s3_bucket.state.bucket
}
