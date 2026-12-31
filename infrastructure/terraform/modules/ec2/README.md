# Cost-Controlled EC2 Module

Reusable EC2 infrastructure for a self-managed Kubernetes laboratory.

## Security controls

- Approved burstable instance types.
- Standard CPU credit mode.
- Encrypted gp3 root volumes.
- Required IMDSv2 tokens.
- Dedicated IAM instance profile.
- Explicit security group association.
- No SSH key pair.
- EC2 termination and Terraform destruction protection.

Public IPv4 addresses support outbound package downloads and AWS
Systems Manager without a NAT gateway. Public inbound access must
not be enabled by the consuming environment.

## Lifecycle

Instances may be stopped between training sessions. Root volumes
remain attached and billable while stopped.

Authorized termination requires a separately reviewed protection
change. Root volumes are configured for deletion on termination.

This module does not install Kubernetes or deploy applications.
