# AWS-F03 — Cost-Controlled VPC Network

**Acceptance date:** 31 December 2026\
**Status:** Deployed and independently verified\
**Infrastructure revision:** `122bff5`\
**Delivery:** Protected pull request #12

## Objective

Establish a reusable, cost-controlled AWS network foundation
for the future EC2, ECS and EKS deployments of the DevOps Order Platform.

## Accepted architecture

Region: `eu-north-1` (Stockholm)

VPC: `10.60.0.0/16`

| Subnet | CIDR | Availability Zone ID |
|---|---|---|
| Public A | 10.60.0.0/24 | eun1-az1 |
| Public B | 10.60.1.0/24 | eun1-az2 |
| Private A | 10.60.16.0/20 | eun1-az1 |
| Private B | 10.60.32.0/20 | eun1-az2 |

```mermaid
flowchart TB
    IGW[Internet gateway]
    subgraph VPC[DevOps Order Platform VPC]
        subgraph A[Availability Zone A]
            PA[Public A]
            PRA[Private A]
        end
        subgraph B[Availability Zone B]
            PB[Public B]
            PRB[Private B]
        end
        RT[Public route table]
        RTA[Private route table A]
        RTB[Private route table B]
        PA --- RT
        PB --- RT
        PRA --- RTA
        PRB --- RTB
    end
    RT --> IGW
Terraform-managed inventory
Resource	Quantity
VPC	1
Subnets	4
Internet gateway	1
Route tables	3
Default internet route	1
Explicit subnet associations	4
Restricted default security group	1
Total	15
AWS also creates implicit default VPC components. These are not
included in the count of Terraform-managed resources.
Security and cost controls
- No automatic public IPv4 assignment.
- Private subnets have no internet default route.
- Default security group has no ingress or egress rules.
- DNS support and DNS hostnames enabled.
- No NAT gateways, Elastic IP addresses or VPC endpoints.
- No EC2 instances or application load balancers in the deployed VPC.
- Managed network tags independently verified.
Estimated incremental idle network cost: USD 0/month under the
accepted design. Future usage and additional resources may introduce charges.
Budget notifications do not constitute a hard spending limit.
Delivery and validation
- Reusable Terraform VPC module.
- Nine mocked VPC module tests passed.
- Eight AWS Lab environment tests passed.
- Seven negative network scope mutation tests passed.
- Required GitOps and Terraform CI checks retained.
- Protected pull request #12 merged.
- Successful post-merge Terraform CI.
- Explicitly authorized deployment using a reviewed saved plan.
Independent live acceptance
All fifteen Terraform-managed resources were recorded in remote state.
The original default VPC was preserved.

AWS API inventory verified the exact subnets, Availability Zones,
internet gateway, route tables, associations and restricted default security group.

Terraform reported zero infrastructure drift.

All ten taggable managed resources were independently verified.
Remote state preservation
AWS Lab uses a dedicated encrypted and versioned S3 state object
with native state locking.

An initial post-plan state snapshot comparison detected a difference.
Independent diagnostics established that only the check-result metadata
differed between the Terraform state pulls.

The actual S3 object version and content, resource inventory,
state lineage, serial and outputs remained identical.

The separate bootstrap state was also preserved. No active lock
objects remained after acceptance.

No state restoration or additional infrastructure apply was required.
Limitations and next steps
This phase establishes the network foundation only. It does not
establish application availability, EC2 compute capacity,
multi-AZ workload resilience or production readiness.

Next: design and provision approved EC2 infrastructure, IAM roles,
security groups and workload connectivity in AWS-F04.

Private acceptance evidence and Terraform state are maintained
outside the Git repository.
Result
PASS — AWS-F03 network foundation technically accepted.
