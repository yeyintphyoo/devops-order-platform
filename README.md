# DevOps Order Platform

A hands-on cloud-native e-commerce platform built to develop practical skills in application delivery, infrastructure automation, security, observability and reliable distributed systems.

The project evolves from Docker Compose to Kubernetes and then to AWS. Each milestone uses protected Git delivery, controlled experiments and independently verified acceptance evidence.

**Current milestone (31 December 2026):** Local Kubernetes, GitOps, AWS Terraform foundation and dedicated AWS VPC deployment are technically accepted.

> This is a production-style engineering lab, not a certified highly available production service. Future capabilities are marked as planned.

## Migration journey

| Deployment stage | Engineering focus | Status |
|---|---|---|
| **Docker Compose** | Containerized application, persistent data, messaging, monitoring | Completed |
| **Local Kubernetes** | Workload orchestration, Cilium networking, GitOps and security | Completed |
| **AWS Terraform foundation** | Secure SSO authentication, protected CI, S3 remote state and native locking | Completed |
| **AWS VPC** | Deployed two-AZ network with independent live acceptance | Completed |
| **EC2 + self-managed Kubernetes** | Secure three-node EC2 infrastructure, followed by Ansible and Kubernetes operations | EC2 accepted; Kubernetes planned |
| **Amazon ECS** | AWS-native container orchestration | Planned |
| **Amazon EKS** | Managed Kubernetes and cloud-native GitOps | Planned |
| **HA and resilience** | Measured failover, recovery, SLOs and disaster recovery | Planned |

Read the [migration portfolio](docs/portfolio/DevOps_Order_Platform_Migration_Portfolio.md) for the detailed journey, architecture trade-offs and future team contribution plan.

## Application architecture

```mermaid
flowchart LR
    CLIENT[Client] --> GW[Cilium Gateway API]
    GW --> API[FastAPI backend]
    API --> DB[(PostgreSQL)]
    API --> CACHE[(Redis)]
    DB -->|Transactional outbox| PUB[Publisher]
    PUB --> MQ[RabbitMQ]
    MQ --> CON[Consumer]
    CON -->|Processed-event records| DB
    API -. Metrics / logs / traces .-> OBS[Observability stack]
    PUB -. Telemetry .-> OBS
    CON -. Telemetry .-> OBS
    OBS --> GRAFANA[Grafana]
```

The backend manages products and orders using FastAPI, SQLAlchemy and PostgreSQL. Order changes and outbound event records are persisted through the transactional outbox pattern. A separate publisher delivers events to RabbitMQ; the consumer uses processed-event tracking to support idempotent processing. Claiming, retry and monitoring mechanisms support controlled reliability experiments—not a guarantee of exactly-once delivery.

The customer-facing frontend is a parallel development workstream; checkout and complete frontend integration are not part of the accepted backend deployment.

## Technology stack

| Layer | Tools and technologies |
|---|---|
| Application | Python, FastAPI, SQLAlchemy, Pydantic, Alembic |
| Data & messaging | PostgreSQL, Redis, RabbitMQ, transactional outbox |
| Container runtime | Docker, Docker Compose, non-root backend image |
| Kubernetes & networking | Kubernetes, Kustomize, Cilium, Gateway API, NetworkPolicies |
| Continuous integration | GitHub Actions, pytest, Ruff, Docker Buildx |
| Artifact security | GHCR, Trivy, Cosign, Syft, CycloneDX SBOM and attestations |
| Continuous delivery | Argo CD, declarative Applications and restricted AppProjects |
| Observability | Prometheus, Grafana, Loki, Tempo, Alloy, OpenTelemetry Collector, custom outbox exporter |
| AWS infrastructure | Terraform, IAM Identity Center, temporary credentials, S3 remote state |
| Future application deployment platforms | Self-managed Kubernetes on EC2, ECS, EKS |

## Local Kubernetes accomplishments

### Platform operations

A three-node local cluster runs the application and its dependencies as declarative Kubernetes workloads. Cilium Gateway API provides local routing for the backend and Grafana.

| Capability | Accepted implementation |
|---|---|
| Application availability | Backend 2/2 replicas available at the recorded acceptance baseline |
| Autoscaling | Backend HPA configured for 2–6 replicas |
| Stateful services | PostgreSQL, RabbitMQ and Redis StatefulSets; initialization Jobs completed |
| Networking | Cilium Gateway API and HTTPRoutes; default-deny NetworkPolicies with explicit allowed traffic |
| Storage | Seven persistent volumes Bound with Retain policy; nine resource deletion protections |
| Observability | Metrics, logs, tracing infrastructure and application/exporter monitoring |
| Workload security | Hardened backend image, controlled namespace permissions, restricted Argo CD projects |

Historical acceptance verified three Ready nodes, 22 Ready running Pods, two completed Pods and four successful HTTP checks: backend liveness, readiness, product catalog and Grafana health. These are recorded observations, not live status badges or an availability SLA.

### GitOps delivery

```mermaid
flowchart LR
    DEV[Developer] --> PR[Pull request]
    PR --> CHECK[Required CI]
    CHECK --> MAIN[Protected main]
    MAIN --> ARGO[Argo CD]
    MAIN --> BUILD[Image CI]
    BUILD --> REG[GHCR]
    ARGO --> K8S[Local Kubernetes]
    REG -->|Approved image reference| K8S
```

GitHub Actions validates the backend and builds container images with vulnerability scanning, signing, SBOM generation and attestations. Dedicated GitOps and Terraform validation checks protect the main branch.

Argo CD manages three standalone Applications with distinct AppProject authorization boundaries:

| Application | Managed resources | Synchronization | Self-heal | Automated prune |
|---|---:|---|---|---|
| platform-bootstrap-local | 2 | Manual | Off | Off |
| order-platform-local | 43 | Manual | Off | Off |
| observability-local | 46 | Automated | On | Off |
| **Total** | **91** | | | |

All three Applications were Synced and Healthy at formal GitOps closure. Resource identities, tracking ownership and deletion protections were preserved. Automated observability self-healing was adopted through an approved protected PR; automated pruning remains disabled for the main Applications.

### Controlled reliability and GitOps experiments

| Experiment | Verified result |
|---|---|
| Resource adoption and tracking | 91/91 original resource identities preserved |
| Self-healing disabled | Intentional ConfigMap drift retained for 213 seconds |
| Self-healing enabled | Recovery observed in 2 seconds; repeat trials in 2 and 3 seconds |
| Controlled automated pruning | Removed unprotected disposable ConfigMap; retained the resource with `Prune=false` |
| Synchronization waves | Creation order verified: `-2 → 0 → 2` |
| Synchronization hooks | Failed PreSync blocked deployment; HookFailed, successful recovery and HookSucceeded lifecycle accepted |
| Lab cleanup | Disposable resources, namespaces and temporary Git worktrees removed; primary workloads preserved |

Timing measurements refer to disposable lab resources. They do not establish application failover time, disaster recovery guarantees or production HA.

## AWS infrastructure automation

### Completed foundation (AWS-F01/F02)

- IAM Identity Center with MFA and temporary AWS CLI/Terraform credentials; no permanent root access keys.
- Terraform account and region safeguards, mocked infrastructure security tests and protected GitHub Actions delivery.
- Secure S3 state bucket with public-access protections, encryption, versioning and native state locking.
- Remote state migration and independent concurrent-lock acceptance.
- Dedicated backend for the AWS lab, separate from bootstrap state; cost monitoring and approval gates.

### Dedicated VPC (AWS-F03)

```mermaid
flowchart TB
    IGW[Internet gateway]
    subgraph VPC[Deployed VPC · 10.60.0.0/16 · eu-north-1]
        subgraph A[AZ A]
            PA[Public · 10.60.0.0/24]
            IA[Private · 10.60.16.0/20]
        end
        subgraph B[AZ B]
            PB[Public · 10.60.1.0/24]
            IB[Private · 10.60.32.0/20]
        end
    end
    IGW --- PA
    IGW --- PB
```

The reusable VPC module is deployed. All 15 Terraform-managed resources passed independent acceptance with zero infrastructure drift. Automatic public IPv4 assignment is disabled; private subnets initially have no internet egress. No NAT gateways, VPC endpoints, Elastic IPs, compute or load balancers are in the accepted network deployment.

**Deployment status:** The VPC and three-node EC2 infrastructure are deployed and independently verified. Secure Systems Manager access, encrypted storage and private inter-node connectivity have been accepted. Self-managed Kubernetes, application migration, ECS and EKS remain planned. Additional billable infrastructure requires separate cost review and authorization.

See the [AWS EC2 infrastructure acceptance](docs/acceptance/aws/aws-ec2-kubernetes-infrastructure.md).

## Local access and development

The existing Kubernetes environment uses local DNS/host mappings:

| Interface | Accepted local route |
|---|---|
| Order Platform API | `http://order.test` |
| Grafana | `http://grafana.order.test` |

These are local lab endpoints, not public services. Docker Compose port mappings are defined by the current Compose configuration; do not assume they match Kubernetes routes.

### Read-only smoke checks

From a machine with access to the accepted local Kubernetes gateway:

```bash
curl -fsS http://order.test/health/live
curl -fsS http://order.test/health/ready
curl -fsS http://order.test/products
```

Previously documented API operations include product listing, retrieval, creation and stock updates, health endpoints and application metrics. Inspect the running FastAPI OpenAPI schema for the exact current order routes and request models.

### Development quick start (fresh disposable environment)

Prerequisites: Git, Docker Engine and Docker Compose, compatible Python tooling, and isolated test dependencies. For Kubernetes, use the environment-specific repository manifests and acceptance documentation.

```bash
git clone https://github.com/yeyintphyoo/devops-order-platform.git
cd devops-order-platform

# Inspect the current Compose configuration and required local secrets first.
docker compose config --quiet
docker compose ps
```

Only after configuring secrets, confirming the current service inventory, and verifying that the environment is disposable, start the required services:

```bash
docker compose up -d --build
```

Do not run this command blindly against the existing Compose reliability lab. It could restart intentionally stopped services or alter preserved test state. Run application tests in an isolated environment so fixtures cannot modify existing PostgreSQL or RabbitMQ data.

## Security and operational safety

- Keep credentials, private evidence, kubeconfigs, local state and Terraform plan/state files out of Git.
- Use least-privilege access, restricted AppProjects and explicit NetworkPolicies; the outbox exporter has a dedicated read-only database role.
- Preserve retained persistent volumes and database/message state; never automatically purge queues or delete outbox records.
- Use `/_test/500` only in controlled local failure tests if the endpoint exists; do not expose it publicly.
- Review infrastructure plans, required CI and costs before applying changes; destructive operations require specific approval.
- Test changes in isolated environments and verify the original workloads after experiments.

## Documentation and evidence

| Topic | Acceptance / design record |
|---|---|
| Original Compose and outbox reliability baseline | [Historical lab note](docs/portfolio/compose-reliability-baseline.md) |
| Application migration journey and future HA roadmap | [Migration portfolio](docs/portfolio/DevOps_Order_Platform_Migration_Portfolio.md) |
| Argo CD AppProject security | [Configuration](gitops/projects/README.md) · [Design](docs/architecture/appproject-security.md) · [Acceptance](docs/acceptance/gitops/argocd-appproject-security.md) · [ADR-003](docs/decisions/ADR-003-appproject-security-boundaries.md) |
| Argo CD Application architecture | [Definitions](gitops/applications/README.md) · [Design](docs/architecture/application-architecture.md) · [Acceptance](docs/acceptance/gitops/argocd-application-architecture.md) |
| Controlled adoption and synchronization | [Adoption](docs/acceptance/gitops/argocd-workload-adoption.md) · [ADR-005](docs/decisions/ADR-005-controlled-workload-adoption.md) · [Initial sync](docs/acceptance/gitops/argocd-initial-manual-synchronization.md) |
| Automated self-healing | [Acceptance](docs/acceptance/gitops/argocd-self-healing.md) · [Policy PR #4](https://github.com/yeyintphyoo/devops-order-platform/pull/4) |
| Controlled automated pruning | [Acceptance](docs/acceptance/gitops/argocd-automated-pruning.md) |
| Synchronization phases and hooks | [Acceptance](docs/acceptance/gitops/argocd-sync-waves-hooks.md) |
| AWS Terraform foundation | [Acceptance](docs/acceptance/aws/aws-terraform-foundation.md) · [Terraform structure](infrastructure/terraform/README.md) |
| AWS VPC implementation | [Protected PR #12](https://github.com/yeyintphyoo/devops-order-platform/pull/12) · [VPC module](infrastructure/terraform/modules/vpc/README.md) · [Live acceptance](docs/acceptance/aws/aws-vpc-network.md) |

The detailed Compose-era observations, test counts and operational cautions are preserved in the historical lab note rather than presented as today's runtime state. Private raw acceptance archives are maintained outside the repository.

## Next milestones: AWS migration and resilience

1. **Completed:** Deploy and independently accept the AWS VPC.
2. Configure Linux and self-managed Kubernetes with Ansible on the accepted three-node EC2 infrastructure (AWS-F05).
3. Deploy and verify the application in the EC2 Kubernetes lab using a cloud-specific overlay.
4. Evaluate ECS task definitions, services, ECR and AWS-native deployment.
5. Deploy to EKS, integrate AWS-native storage/networking/IAM, and reconcile through Argo CD.
6. Establish service-level objectives, test node and dependency failures, validate backup/restore, measure recovery and document trade-offs.

The long-term production-style design will evaluate multi-AZ workload placement, safe rollouts, autoscaling, managed data services, cost controls and disaster recovery. These are future engineering targets, not claims of completed HA or production readiness.

## Contributing

The goal is to make this platform easy for engineers to learn from, operate and extend. Potential contributions include frontend and API features, IaC modules, workload security, automated testing, observability, recovery exercises and documentation.

- Open an issue describing the goal, scope and acceptance criteria.
- Work on an isolated feature branch and add relevant tests.
- Open a pull request with validation evidence, risks, cost implications and rollback considerations.
- Preserve branch protection, existing runtime data and infrastructure approval boundaries.
- Document measured outcomes and known limitations.

**Build → Deploy → Observe → Test → Recover → Improve**

---

**Evidence boundary:** Milestones and figures reflect recorded project acceptance, not an independent live audit. Current infrastructure source baseline: [`122bff5`](https://github.com/yeyintphyoo/devops-order-platform/commit/122bff5) (AWS VPC implementation).
