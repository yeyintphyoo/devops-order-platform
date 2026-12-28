# Terraform State Bootstrap

This root module provisions a private S3 bucket for Terraform state.

## Security controls

- Authorized AWS account and Stockholm region validation.
- Temporary AWS IAM Identity Center authentication.
- All four S3 public access blocks enabled.
- Bucket-owner-enforced object ownership.
- State object versioning.
- SSE-S3 encryption.
- HTTPS-only access.
- Terraform lifecycle deletion protection.

## State management

Initial deployment uses private local state outside the repository.
After independent acceptance, state will be migrated to S3.

Planned remote state keys:

- bootstrap/terraform.tfstate
- environments/aws-lab/terraform.tfstate

Native S3 state locking will be enabled during backend configuration.

Application of this configuration requires explicit approval.
Credentials, state files, plans and local variable files must never
be committed to Git.

## Remote backend configuration

The partial S3 backend requires:

- Private bucket name supplied through a local backend configuration file.
- Approved AWS account restriction supplied through `allowed_account_ids`.
- Temporary AWS SSO authentication.
- Stockholm region, encryption and native S3 state locking.
- The dedicated `bootstrap/terraform.tfstate` state key.

Existing local bootstrap state must be backed up and migrated through a
separately authorized migration procedure. Never initialize this backend
against an existing local state using `-reconfigure` as a substitute for
state migration.

CI initialization must use `-backend=false`.
