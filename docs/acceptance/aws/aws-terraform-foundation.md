# AWS-F02 — Terraform Infrastructure Foundation

## Acceptance record

- Technical acceptance: 2026-12-29
- Approved revision: 498b611fc73da3a05cbd8442938516c02f77bc57
- AWS region: eu-north-1
- Terraform version: 1.16.1
- AWS provider version: 6.75.0

## Authentication and authorization

AWS IAM Identity Center provides interactive authentication
with multi-factor authentication and temporary role credentials.

Terraform uses the named AWS CLI profile without permanent
root or IAM user access keys.

Root MFA is enabled and root access keys are absent.

## Terraform architecture

The repository provides separate Terraform configurations for:

- Secure AWS state bootstrap.
- AWS lab environment.
- Reusable infrastructure modules.

Deployment safeguards validate the expected AWS account,
authorized region and assumed-role identity.

## Protected infrastructure delivery

The main branch requires both GitOps and Terraform CI checks.

Infrastructure validation uses mocked providers without
deploying AWS resources during CI.

| Engineering gate | Result |
|---|---|
| AWS lab security tests | 7/7 passed |
| Bootstrap security tests | 11/11 passed |
| Lifecycle protections | 6/6 passed |
| Negative lifecycle tests | 7/7 passed |
| Unsafe backend mutations | 8/8 rejected |

## Secure remote state

The S3 Terraform backend was deployed with:

- All four public access restrictions enabled.
- BucketOwnerEnforced ownership.
- AES256 server-side encryption.
- Object versioning.
- HTTPS-only access policy.
- Destruction protection.
- Native S3 state locking.

Independent AWS verification confirmed the intended
security configuration and zero infrastructure drift.

## State migration and concurrency

The bootstrap state was migrated to S3.

All six managed resources and two data sources were
preserved. The state metadata transition was documented
and the original local state backup was retained privately.

Concurrent Terraform plans verified native S3 locking
and automatic lock release.

The AWS lab configuration uses a separate remote state key.
No AWS lab infrastructure has been deployed.

## Cost management

- Monthly AWS budget: USD 20.
- Actual spending alerts: 25%, 50%, 75%, 85%, 100%.
- Forecast spending alert: 100%.
- Estimated monthly S3 cost: USD 0.343.
- S3 planning allowance: USD 1.00.

Cost estimates are not guaranteed charges.
Budget notifications do not impose a hard spending limit.

## Protected delivery history

| Pull request | Purpose |
|---|---|
| #8 | Terraform infrastructure foundation |
| #9 | Secure S3 state bootstrap |
| #10 | Secure remote backend configuration |

## Final accepted inventory

| Component | Accepted inventory |
|---|---|
| S3 state buckets | 1 |
| Managed bootstrap resources | 6 |
| Managed AWS lab resources | 0 |
| Unexpected infrastructure drift | None |

## Evidence handling

Terraform state, deployment variables, saved plans and
account-specific configuration remain in private storage.

No sensitive operational evidence is included in this
public acceptance document.

## Next phase

AWS-F03 — Terraform VPC and network infrastructure.

All additional AWS deployments require independent plan,
security, cost and deployment authorization gates.

**AWS-F02 technical acceptance: PASS**
