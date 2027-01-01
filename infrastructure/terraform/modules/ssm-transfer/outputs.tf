output "bucket_name" {
  description = "Ansible temporary transfer bucket name."
  value       = aws_s3_bucket.this.id
}

output "bucket_arn" {
  description = "Ansible temporary transfer bucket ARN."
  value       = aws_s3_bucket.this.arn
}
