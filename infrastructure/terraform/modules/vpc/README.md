# Reusable AWS VPC Module

Creates a cost-controlled, IPv4 network foundation
across multiple Availability Zones.

## Architecture

- Private RFC1918 /16 VPC.
- Public /24 subnets.
- Private /20 subnets.
- Shared public route table with internet gateway.
- Dedicated isolated private route tables.
- Automatic public IPv4 assignment disabled.
- Restricted default security group.
- DNS support and DNS hostnames enabled.

Subnet CIDRs are derived deterministically from allocation
numbers. Input validation rejects duplicate and overlapping
subnet allocations.

## Boundaries

No NAT gateways, VPC endpoints, Elastic IPs, load balancers
or compute resources are created.

Application-specific security groups and private internet
egress are managed in later implementation phases.

Provider authentication, remote state and deployment
authorization belong to the calling root configuration.
