# EC2 Kubernetes Access Module

Provides a dedicated IAM instance profile and security group
for the self-managed Kubernetes laboratory.

## IAM

Only EC2 is trusted to assume the dedicated role.
The role receives AmazonSSMManagedInstanceCore.

No IAM users, permanent credentials, administrative policy,
or Terraform state access are provisioned.

## Networking

- No public inbound rules.
- Private communication between members of the node security group.
- Outbound TCP 443 for Systems Manager and software downloads.
- Outbound TCP 80 for package repositories.

Internal communication permits all protocols within the dedicated
node group. Kubernetes NetworkPolicies remain necessary for
workload-level isolation.

Only the approved laboratory nodes should use this security group.
