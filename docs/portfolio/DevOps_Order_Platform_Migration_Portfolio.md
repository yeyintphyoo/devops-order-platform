# DevOps Order Platform
## Migration portfolio · Local Kubernetes retrospective & AWS roadmap

**Author:** Ye Yint Phyo\
**Portfolio baseline:** 31 December 2026\
**Project:** [devops-order-platform](https://github.com/yeyintphyoo/devops-order-platform)\
**Current milestone:** Local Kubernetes and GitOps acceptance completed; AWS VPC deployed and independently accepted.

> A practical engineering journey: build an application, containerize it, operate it on Kubernetes, move it to AWS, and progressively improve its availability, security, automation and resilience. The objective is a repeatable platform that a team can maintain and extend—not only a successful deployment.

## 1. Migration journey at a glance

| Stage | Deployment environment | Outcome / objective | Status |
|---|---|---|---|
| 01 | Docker Compose | Local application integration, container networking, persistence and monitoring | Achieved |
| 02 | Local Kubernetes | Declarative workloads, orchestration, traffic routing, security, observability and GitOps | Achieved |
| 03 | AWS foundations | SSO, Terraform CI, secure S3 state and locking | Achieved |
| 04 | AWS VPC | Dedicated network across two Availability Zones | Achieved |
| 05 | EC2 + self-managed Kubernetes | Secure three-node EC2 infrastructure with Terraform, followed by Ansible-based cluster administration | EC2 accepted; Kubernetes planned |
| 06 | Amazon ECS | AWS-native container orchestration and task/service management | Planned |
| 07 | Amazon EKS | Managed Kubernetes control plane, AWS-native integrations and GitOps | Planned |
| 08 | Production-style engineering | Measurable HA, recovery, security, cost controls and team ownership | Planned |

Each deployment approach is a separate learning milestone. We will preserve the existing local environment and use controlled, separately approved AWS deployments, not replace or destroy one environment to create another.

## 2. Application architecture — what we already built

The platform is an event-driven e-commerce order service with a FastAPI backend and a frontend under active development. A PostgreSQL database holds products and orders. Order creation also records an outbox event; a publisher forwards events to RabbitMQ, and a consumer applies idempotent processing using a processed-event record. Redis is available to the application stack.

```mermaid
flowchart LR
  U[Client / frontend] --> G[Cilium Gateway API]
  G --> API[FastAPI backend]
  API --> DB[(PostgreSQL)]
  API --> R[(Redis)]
  DB -->|Pending outbox events| PUB[Outbox publisher]
  PUB --> MQ[RabbitMQ]
  MQ --> CON[Consumer]
  CON -->|Processed-event records| DB
  API -. Telemetry .-> OBS[Observability stack]
  PUB -. Telemetry .-> OBS
  CON -. Telemetry .-> OBS
  OBS --> GF[Grafana dashboards]
```

The diagram is a logical architecture, not a complete inventory of network connections. In particular, the frontend remains a separate ongoing workstream and is not part of the completed local backend GitOps acceptance.

### Core services

| Layer | Components | Purpose |
|---|---|---|
| Application | FastAPI, Python, SQLAlchemy | Product/order APIs and business logic |
| Data | PostgreSQL, Redis | Persistent business state and supporting cached state |
| Messaging | RabbitMQ, publisher, consumer | Asynchronous order event delivery and processing |
| Reliability pattern | Transactional outbox, event deduplication, retry and claim handling | Reduce event-loss risk and tolerate duplicate delivery; this is not an exactly-once guarantee |
| Observability | Prometheus, Grafana, Loki, Tempo, Alloy, OpenTelemetry Collector, outbox exporter | Metrics, logs, traces and operational visibility |
| Delivery | GitHub Actions, GHCR, Argo CD | Build, publish and reconcile container workloads |

## 3. Stage 01 — Docker Compose: the starting point

We first built and integrated the backend, PostgreSQL, RabbitMQ, Redis, publisher, consumer and monitoring services as containers. NGINX provided a reverse proxy. The local Compose environment established how components communicate, how the application connects to its dependencies and how HTTP health endpoints indicate readiness.

**What I learned:** container images, service discovery, environment configuration, persistent volumes, reverse proxying, health checks, log inspection and the business event flow.

**Why move forward?** Compose is excellent for development and integration on one host. It is not, by itself, a multi-node scheduler, a high-availability platform or a GitOps reconciliation system. The next step was to separate desired application configuration from individual container operations.

## 4. Stage 02 — Local Kubernetes: accomplished

### 4.1 Platform architecture

```mermaid
flowchart TB
  DEV[Developer] -->|Pull request| GIT[Protected Git main]
  GIT --> CI[GitHub Actions: validation / build / security]
  CI --> IMG[GHCR: signed image + SBOM]
  GIT --> ARGO[Argo CD]
  IMG --> APP
  ARGO --> BOOT[platform-bootstrap-local]
  ARGO --> APP[order-platform-local]
  ARGO --> O[observability-local]
  subgraph K8S[Local Kubernetes: 3 nodes]
    BOOT
    APP
    O
    GW[Cilium Gateway API + HTTPRoute] --> APP
    GW --> O
    APP --> PVC[Persistent volumes]
    O --> PVC
  end
  USERS[Local clients] --> GW
```

### 4.2 Accomplishment checklist

| Area | What was demonstrated | Why it matters |
|---|---|---|
| Cluster | Three nodes accepted as Ready | Workload scheduling across nodes |
| Workload deployment | Deployments, Services, StatefulSets, Jobs, ConfigMaps and persistent storage | Declarative application lifecycle |
| Networking | Cilium Gateway API; backend via `order.test`, Grafana via `grafana.order.test` | Standardized HTTP routing and separate application boundaries |
| Security | Default-deny NetworkPolicies, explicit permitted traffic, hardened non-root backend image | Reduce unnecessary network and runtime privileges |
| Scaling | Backend HPA configured for 2–6 replicas; 2/2 available at the accepted baseline | Foundation for demand-based scaling; load-based scaling performance is not yet measured |
| Initialization | Database migration and RabbitMQ topology initialization Jobs completed | Repeatable prerequisite setup |
| Observability | Metrics, logs and tracing stack; application and Grafana HTTP health checks | Operational diagnosis and acceptance |
| Supply chain | GitHub Actions build/test, vulnerability scanning, signing/verification, SBOM and attestations | Traceable and auditable delivery |
| GitOps | Standalone Applications, AppProjects, trusted Argo CD TLS, protected repository and CI | Separation of source, authorization and reconciliation |
| Deletion safety | Unique resource ownership, protected resources, PV retention and guarded pruning | Reduce risk of unintended deletion |

### 4.3 GitOps policy: intentional, not indiscriminate automation

| Argo CD Application | Automated sync | Self-heal | Automated prune | Accepted state |
|---|---|---|---|---|
| observability-local | Enabled | Enabled | Disabled | Synced / Healthy |
| order-platform-local | Manual | Not enabled | Not enabled | Synced / Healthy |
| platform-bootstrap-local | Manual | Not enabled | Not enabled | Synced / Healthy |

Additional controls: `allowEmpty=false` on the automated Application; shared-resource conflict protection; restricted AppProjects. The deployment change for observability was approved through a protected pull request and independently accepted.

In GitOps, **sync** deploys desired state, **self-heal** corrects live drift when authorized, and **prune** removes resources no longer defined in Git. They are separate capabilities and should be enabled according to workload risk.

### 4.4 Evidence and acceptance record

These are reported historical acceptance results supplied during the project—not a new live cluster audit.

| Demonstration | Recorded result |
|---|---|
| Global resource ownership | 91/91 resources: 46 observability, 43 order-platform, 2 bootstrap |
| Resource identity and protection | Original identities and unique tracking preserved; 9/9 deletion protections |
| Persistent volume protection | 7/7 Bound with Retain policy |
| Detailed runtime baseline (23 Dec) | 3 Ready nodes; 22/22 running Pods Ready; 2 completed Pods; backend 2/2 |
| Self-healing disabled | Deliberate disposable ConfigMap drift persisted for 213 seconds |
| Self-healing enabled | Automatic recovery observed in 2 seconds; repeated trials in 2 and 3 seconds; original resource UID preserved |
| Automated pruning lab | Unprotected control pruned; resource annotated `Prune=false` retained; anchor preserved |
| Synchronization waves | Independent Kubernetes creation evidence demonstrated `-2 → 0 → 2`, with observed 2-second intervals |
| Synchronization hooks | Failed PreSync deployment blocking, HookFailed cleanup, successful recovery and HookSucceeded lifecycle accepted |
| Business endpoint checks | Backend liveness, readiness, product catalog and Grafana health all returned HTTP 200 during acceptance |
| Final GitOps closure | All three Applications Synced / Healthy; isolated lab resources removed; production lab policy preserved |

The self-healing measurements apply to the disposable ConfigMap experiment, not application failover, database recovery or an availability SLA. Pruning was enabled only in an isolated laboratory and remained disabled for the three main Applications.

### 4.5 Engineering evidence in Git

| Milestone | Published record |
|---|---|
| Resource ownership & lifecycle protection | Commit `7849b32` |
| Automated sync | Commit `59affca` |
| Controlled observability self-healing | [PR #4](https://github.com/yeyintphyoo/devops-order-platform/pull/4), commit `adfd4fa` |
| Self-healing acceptance | [PR #5](https://github.com/yeyintphyoo/devops-order-platform/pull/5), commit `9ac79d4` · [acceptance note](https://github.com/yeyintphyoo/devops-order-platform/blob/9ac79d4/docs/acceptance/gitops/argocd-self-healing.md) |
| Controlled automated pruning | [PR #6](https://github.com/yeyintphyoo/devops-order-platform/pull/6), commit `b606f67` · [acceptance note](https://github.com/yeyintphyoo/devops-order-platform/blob/b606f67/docs/acceptance/gitops/argocd-automated-pruning.md) |
| Synchronization phases and hook lifecycle | Commit `14542c7` · [acceptance note](https://github.com/yeyintphyoo/devops-order-platform/blob/14542c7/docs/acceptance/gitops/argocd-sync-waves-hooks.md) |

The project maintains private evidence archives and checksums. Portfolio publications should contain sanitized summaries, not private state files, sensitive logs, tokens, kubeconfigs or account information.

### 4.6 What the local lab taught me about resilience

A worker reboot in December caused seven Pods to be affected and eight additional restarts. Workloads recovered automatically, and persistent volume bindings were preserved. The root cause was not established.

This was a useful real-world lesson: automatic reconciliation is valuable, but recovery after one incident is not proof of high availability, zero data loss or multi-failure tolerance. We must define service-level goals and deliberately test failures later.

## 5. AWS foundation: our next migration boundary

We have completed secure AWS authentication with IAM Identity Center, MFA and temporary credentials—no permanent root keys. Terraform uses a protected Git delivery workflow and a secure S3 remote state backend with native state locking. The original state, bootstrap resources and dedicated environment backend were verified.

The network module is merged into protected main ([PR #12](https://github.com/yeyintphyoo/devops-order-platform/pull/12), commit `122bff5`). The approved saved plan was applied. All fifteen managed resources passed independent live verification with zero Terraform drift. See the [network acceptance record](../acceptance/aws/aws-vpc-network.md).

```mermaid
flowchart TB
  IGW[Internet gateway]
  subgraph VPC[Deployed VPC · 10.60.0.0/16 · Stockholm]
    direction LR
    subgraph A[AZ A]
      PA[Public A: 10.60.0.0/24]
      PRA[Private A: 10.60.16.0/20]
    end
    subgraph B[AZ B]
      PB[Public B: 10.60.1.0/24]
      PRB[Private B: 10.60.32.0/20]
    end
  end
  IGW --- PA
  IGW --- PB
```

- 15 deployed managed resources (including restricted default security group), no updates or deletions.
- Two public and two private subnets; private egress currently isolated; automatic public IPv4 assignment disabled.
- No NAT gateways, VPC endpoints, Elastic IPs, compute or load balancers in the accepted plan.
- Estimated incremental idle network cost: USD 0/month; existing S3 planning allowance: USD 1/month; account budget: USD 20/month. Budget notifications are not a spending cap.
- Terraform apply was explicitly approved and successfully completed. Compute and connectivity will be planned and cost-reviewed separately.

## 6. Why migrate through EC2, ECS and EKS?

| Dimension | Docker Compose | Local Kubernetes | EC2 + self-managed K8s | Amazon ECS | Amazon EKS |
|---|---|---|---|---|---|
| Primary skill | Containers and integration | Kubernetes operations | Cloud VM + cluster operations | AWS-native orchestration | Managed Kubernetes and cloud integrations |
| Infrastructure | Local host | Local nodes | Terraform provisions instances and network | Terraform provisions ECS and dependencies | Terraform provisions EKS and dependencies |
| Configuration | Compose YAML | Kubernetes manifests | Ansible + cloud-specific Kubernetes overlay | Task definitions and services | Kubernetes manifests, Helm/Kustomize |
| Delivery | Local/CI scripts | Argo CD | Argo CD | GitHub Actions + ECS deployment | Argo CD |
| Benefit | Fastest development loop | Portable workloads and declarative control | Full control of OS and cluster | AWS-managed orchestration, IAM integration | Managed control plane, Kubernetes ecosystem |
| Trade-off | Single-host limits | Cluster maintenance | Highest OS/control plane responsibility | ECS-specific definitions and operations | Cluster fee, AWS networking and add-on complexity |
| Intended use | Developer integration | Repeatable lab | Short-lived hands-on cloud lab | AWS-native deployment comparison | Production-style Kubernetes lab |

The same application and its verified event flow are reused; the deployment mechanisms, identities, networking and storage adapters change. ECS deployments require task definitions rather than copying Kubernetes manifests directly. EKS retains the Kubernetes API but still requires cloud-specific networking, storage and IAM configuration.

### AWS-F04–F06: EC2 + self-managed Kubernetes

1. **AWS-F04 — Complete technical acceptance:** EC2 sizing, encrypted gp3 storage, IAM instance roles, private connectivity, security groups, Systems Manager access and cost-controlled operations. See the [AWS EC2 infrastructure acceptance](../acceptance/aws/aws-ec2-kubernetes-infrastructure.md).
2. Provision approved infrastructure via Terraform. Use Systems Manager where appropriate; avoid unrestricted SSH or public Kubernetes API exposure.
3. Configure supported Linux nodes with Ansible; install and bootstrap Kubernetes using an explicitly selected distribution and supported CNI.
4. Create a cloud-specific Kustomize overlay and storage/networking adapters. Do not blindly copy local Gateway addresses or local storage classes.
5. Deploy the backend and required dependencies first, then observability and Argo CD according to available resources.
6. Verify HTTP endpoints, order/event processing, persistence, identity, logs/metrics/traces and versioned delivery.
7. Record resource utilization, operating cost and teardown or stop procedures.

A single-node lab is an economical learning option when sized appropriately; it has no node-level HA. If a multi-node lab is needed, authorize its additional cost explicitly. The current private subnet design must be extended responsibly before nodes need outbound internet or service access.

### AWS-F07: ECS

- Publish an approved application image to ECR; validate image integrity without duplicating secrets.
- Define ECS task execution and task roles, container resources, environment/secret references and health checks.
- Choose EC2 launch type or Fargate based on a reviewed cost model.
- Deploy service replicas, network and load balancing according to approved scope.
- Evaluate ECS rollout, scaling, task recovery, logging and the equivalent business flow.
- Compare ECS operations and cost with self-managed Kubernetes using measured results.

### AWS-F08: EKS

- Provision a supported EKS cluster and worker capacity, with controlled API access, workload IAM and VPC connectivity.
- Integrate EBS CSI, ingress/load balancing, DNS and secrets as applicable.
- Reuse the Kubernetes application definitions through an EKS overlay and install Argo CD.
- Verify readiness, network boundaries, rollout, storage, autoscaling and GitOps reconciliation.
- Run the cluster only for approved learning periods until a sustainable budget is agreed. An EKS control plane and supporting services are billable.
- Separate cloud infrastructure lifecycle (Terraform) from application lifecycle (GitOps); do not manage the same objects from competing controllers.

## 7. Production-style HA and resilience — future acceptance plan

High availability means keeping the service useful despite failure; resilience means recovering predictably from disruption. Multiple healthy replicas, Kubernetes self-healing and a multi-AZ network are building blocks, not proof of either goal.

| Capability | Candidate production design | Acceptance evidence required |
|---|---|---|
| Compute availability | Replicas across nodes and AZs; topology spread, anti-affinity, PodDisruptionBudgets | Controlled node/AZ loss test; measure successful request rate and recovery time |
| Safe rollout | Readiness/startup checks, rolling updates, resource budgets; controlled rollback | Deploy a deliberately unhealthy release in a lab; show rollback and service impact |
| Scaling | Resource requests/limits, HPA and suitable node/task scaling | Repeatable load test; observe replicas, latency, errors, queue backlog and recovery |
| Database durability | Managed PostgreSQL Multi-AZ candidate, backups, point-in-time recovery; verify application migration compatibility | Controlled failover and independent restore to separate target; record RTO/RPO |
| Queue reliability | Durable messaging, acknowledgements, retries, DLQ strategy, outbox and consumer deduplication | Stop consumer/publisher; recover; reconcile orders, events and duplicates |
| Cache failure | Define tolerated Redis failures and application degradation behavior | Test Redis interruption; check business correctness and recovery |
| Network security | Private workloads, approved egress, TLS, least privilege, ingress policy | Allowed/denied traffic tests, independent network inventory and TLS checks |
| Observability | Service dashboards, useful alerts, correlation IDs/traces, bounded retention | Demonstrate alert, triage and recovery for a controlled failure; measure alert delivery |
| Disaster recovery | Versioned IaC, protected backups and documented restoration/runbooks | Rebuild isolated environment, restore data, verify order flow and record duration |
| Cost control | Budget alerts, tagged resources, explicit cost review and timed deployments | Cost inventory before/after experiments, teardown verification and billing review |

### Proposed service-level targets

These are **discussion starters only**, not measured guarantees or accepted production SLAs.

- Availability SLO: 99.9% of valid service requests succeed over a defined 30-day window, with a documented error budget and exclusions.
- Latency: define a p95 target after collecting realistic workload baselines.
- Recovery time objective (RTO): agree the maximum acceptable restoration time for each dependency and the end-to-end order flow.
- Recovery point objective (RPO): agree the maximum acceptable data loss and demonstrate it through backup/restore testing.
- Event integrity: reconcile application orders against expected outbox and processed-event records after recovery; define an allowed delay for eventual processing.

Choose the actual targets with the team and validate through controlled experiments. Do not claim production readiness until results, limitations and costs are documented.

## 8. Team collaboration: turning the lab into a shared platform

### Suggested repository organization

Preserve the current structure and extend it rather than reorganizing it just to match a diagram.

```text
backend/                          # Application and event processing
k8s/
  overlays/local/                 # Existing, accepted local deployment
  overlays/aws-ec2/               # Proposed cloud-specific overlay
  overlays/aws-eks/               # Proposed EKS-specific overlay
gitops/                           # Argo CD Application and project configuration
infrastructure/terraform/         # Existing reusable modules, bootstrap, environments
infrastructure/ansible/           # Proposed EC2 configuration
infrastructure/ecs/               # Proposed ECS deployment definitions
docs/acceptance/                  # Existing engineering acceptance records
docs/portfolio/                   # Suggested migration record
docs/runbooks/                    # Proposed operational guides
docs/adr/                         # Proposed architecture decision records
```

### How contributors can help

| Workstream | Example contribution |
|---|---|
| Application | Improve tests, order validation, idempotency, API behavior and documentation |
| Frontend | Complete customer journeys and backend integration |
| Infrastructure | Reusable Terraform modules, least-privilege IAM, cost safeguards and mocked tests |
| Kubernetes / GitOps | Cloud overlays, health checks, storage, rollout safety and policy validation |
| SRE / observability | SLOs, dashboards, alerts, load tests, incident analysis and resilience experiments |
| Security | CI supply-chain checks, secrets handling, image hardening and network policy |
| Documentation | Architecture decisions, onboarding, evidence summaries and runbooks |

### Suggested contribution workflow

1. Open a GitHub issue with the problem, desired outcome, scope, risks and acceptance criteria.
2. Create a feature branch or linked worktree. Do not commit credentials, Terraform state, kubeconfigs or private evidence.
3. Develop the smallest useful change; add or update automated tests.
4. Open a pull request with implementation scope, validation output, rollback approach and estimated infrastructure cost if relevant.
5. Review using the required CI checks; retain protected main and the established GitOps/Terraform validation boundaries.
6. Obtain explicit approval for real infrastructure changes and destructive operations.
7. Deploy to an isolated environment first, verify independently and publish sanitized acceptance evidence.
8. Capture lessons in a runbook or architecture decision record. Clean up disposable resources, branches and worktrees after approval.

A useful first-team backlog: (1) define SLOs, (2) build repeatable smoke/load tests, (3) add EC2/Kubernetes integration, (4) design backup/restore experiments, (5) implement cost-aware deployment/cleanup automation.

## 9. Standard migration acceptance checklist

Use this checklist for EC2, ECS and EKS so that comparisons are fair.

- [ ] Previous environment remains healthy; exact baseline recorded.
- [ ] Infrastructure plan, security and cost reviewed and approved; state is protected.
- [ ] Business endpoint and order/event behavior verified.
- [ ] Data persistence and recovery implications understood.
- [ ] Image version, Git revision and deployment identity traceable.
- [ ] Workload readiness and observability independently verified.
- [ ] Failure experiment measures the actual service impact and recovery.
- [ ] Rollback and cleanup procedures verified.
- [ ] Sanitized acceptance documentation and peer review completed.
- [ ] Remaining limitations, open issues and costs recorded honestly.

## 10. Portfolio narrative

I started with a containerized FastAPI order platform to learn how business services, databases, messaging and observability work together. I then migrated the application to a local three-node Kubernetes environment, implementing Cilium Gateway API, GitOps, network isolation, scaling controls and persistent storage protection.

I went beyond basic deployment by testing synchronization, live-state drift, self-healing, pruning safeguards and lifecycle hooks in isolated labs, preserving the original workload resources. I established AWS authentication and Terraform CI with remote state locking, and deployed and independently accepted a cost-controlled VPC.

With the three-node EC2 infrastructure accepted, the next chapter is to install self-managed Kubernetes, migrate the same application, compare its operation with ECS and then migrate the Kubernetes deployment to EKS. My longer-term goal is a production-style platform with measurable HA and resilience, repeatable recovery tests, clear ownership and a team contribution process.

**Engineering mindset:** build → deploy → observe → test failure → recover → document → improve.

---

**Evidence boundary:** This note is reconstructed from the project's reported acceptance results and repository milestones shared in our sessions. It is not a fresh audit of the repository, AWS account or cluster. The AWS deployment choices, resilience targets and contribution workflow are recommendations to be reviewed and implemented; they are not claims of completed production capabilities.
