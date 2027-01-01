# Ansible SSM Transfer Bucket

Creates a dedicated S3 bucket for temporary Ansible module and file
transfers through the amazon.aws.aws_ssm connection plugin.

## Security controls

- BucketOwnerEnforced object ownership.
- All four S3 public access protections.
- AES256 server-side encryption.
- HTTPS-only bucket policy.
- Versioning must never be enabled.
- Object Lock disabled.
- One-day expiration and incomplete multipart upload cleanup.
- Forced deletion disabled.
- Terraform prevent_destroy lifecycle safeguards.

Lifecycle cleanup is asynchronous and does not replace normal
Ansible file cleanup.

## Operational boundaries

This bucket must never contain Terraform state or application backups.

The controller authenticates through AWS IAM Identity Center.
EC2 instances use their existing SSM instance profile and presigned
transfer URLs. No additional S3 permissions are granted to the nodes.

Activation requires explicit environment variables and an approved plan.
Disabling or removing deployed resources requires a separately reviewed
retirement procedure. Terraform lifecycle protections are not a
substitute for reviewing deletion plans.
