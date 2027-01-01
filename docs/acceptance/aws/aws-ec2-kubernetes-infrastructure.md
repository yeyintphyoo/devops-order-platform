# AWS-F04 — Secure Three-Node EC2 Infrastructure

## Status

**Complete technical acceptance — 2027-01-01**

Technical revision: `8c6f4eb4cb63a9cb2d6ff45a1f2a1a9b378037f5`

Protected infrastructure delivery: PR #15.

## Objective

Establish a cost-controlled AWS infrastructure foundation for migrating
the locally validated DevOps Order Platform to self-managed Kubernetes.

This phase provisions EC2 infrastructure only. Kubernetes and application
migration are subsequent milestones.

## Architecture

Region: Europe (Stockholm), eu-north-1.

| Node | Instance type | vCPU | Memory | gp3 storage |
|---|---|---:|---:|---:|
| Control plane | t3.medium | 2 | 4 GiB | 20 GiB |
| Worker 01 | t3.large | 2 | 8 GiB | 30 GiB |
| Worker 02 | t3.large | 2 | 8 GiB | 30 GiB |
| Total | | 6 | 20 GiB | 80 GiB |

The nodes are distributed across two Availability Zones in the
dedicated AWS Lab VPC, 10.60.0.0/16.

The control plane and first worker occupy one Availability Zone.
The second worker occupies another Availability Zone.

A single control plane does not provide control-plane high availability.

## Infrastructure automation

- Reusable Terraform EC2 and access modules.
- Explicit deployment activation, disabled by default.
- Approved immutable Ubuntu AMI.
- Locked Terraform provider dependencies.
- Account and region deployment safeguards.
- Mocked security tests and negative mutation tests.
- Protected GitHub Actions validation.
- Deployment through an authorized saved Terraform plan.
- Native S3 remote state locking.

## Security architecture

- AWS IAM Identity Center authentication.
- Temporary administrative credentials with no permanent root access keys.
- Dedicated EC2 IAM role and instance profile.
- AmazonSSMManagedInstanceCore policy.
- No additional inline role policies.
- No EC2 SSH key pairs.
- No public inbound security group rules.
- Private communication through security group self-reference rules.
- Public outbound TCP 80 and 443 for lab dependencies and management.
- IMDSv2 required.
- Encrypted gp3 root volumes.
- Accidental termination protection.
- Instance stop operations permitted.

The nodes have public IPv4 addresses for cost-controlled outbound
connectivity without a NAT gateway. Internet-originated inbound access
is not authorized by the node security group.

## Deployment acceptance

| Verification | Result |
|---|---|
| Approved resource additions | 11/11 |
| Infrastructure updates and deletions | 0 |
| Existing network resources | 15/15 preserved |
| Managed AWS Lab resources | 26 |
| Managed bootstrap resources | 6 |
| EC2 instances | 3/3 healthy |
| Availability Zones | 2 |
| Encrypted storage | 80 GiB |
| Systems Manager registration | 3/3 online |
| Directional private TCP paths | 6/6 |
| Temporary connectivity listeners | Removed |
| Public inbound access | None |
| Proposed managed Terraform changes | Zero |

## Operational continuity

A private cluster management command was prepared with status,
start and stop operations.

The status command verifies approved instance identities,
private addresses and root-volume identities.

The user performed a stop/start cycle. Post-restart verification
confirmed EC2 health, SSM connectivity and unchanged managed
infrastructure.

The scripted start/stop cycle itself was not independently tested.

Automatically assigned public IPv4 addresses may change on restart.

Terraform initially reported refreshed public addressing and aggregate
IAM and security group attributes. Independent verification confirmed
the original approved permissions and zero proposed managed resource
changes. No additional Terraform apply was required.

## Cost planning

| Component | Estimated monthly USD |
|---|---:|
| EC2, 40 cluster operating hours | 8.64 |
| Public IPv4 addresses | 0.60 |
| 80 GiB gp3 storage | 6.69 |
| S3 planning allowance | 1.00 |
| Contingency | 2.00 |
| Total | 18.93 |

The account has a USD 20 monthly cost budget with six notifications.

The runtime assumption is 40 hours per node per month.
EBS storage remains chargeable when instances are stopped.

Budget notifications are not a hard spending cap.
The operator is responsible for controlling running hours.

## Limitations

- Single control plane; no control-plane HA.
- Lab security boundaries, not a production security baseline.
- No managed Kubernetes service yet.
- No application or persistent data migration yet.
- Routine shutdown after Kubernetes installation requires an
  appropriate workload and cluster shutdown procedure.

## Evidence and acceptance

Detailed Terraform state, deployment plans, AWS inventory and
operational evidence are archived privately.

No AWS account identifiers, credentials, private runtime configuration,
instance identifiers or state files are published in this document.

## Next milestone

AWS-F05 — Ansible automation and self-managed Kubernetes installation,
including container runtime, kubeadm, Kubernetes networking and
cluster validation.
