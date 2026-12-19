# DevOps Order Platform — GitOps Architecture

## 1. Purpose

This project implements a production-oriented, cloud-native order
processing platform and provides a practical environment for
Kubernetes operations, CI/CD, security, observability and GitOps.

The GitOps architecture separates application delivery from
infrastructure provisioning and environment-specific configuration.

## 2. Current Implementation Status

As of 2026-12-09:

- Docker Compose application deployment: implemented.
- Local Kubernetes infrastructure: implemented.
- Kubernetes application deployment: implemented.
- Kubernetes observability platform: implemented.
- Application CI and signed image publication: implemented.
- Kustomize environment overlays: implemented and validated.
- Argo CD installation and reconciliation: planned.
- AWS infrastructure deployment: planned.

## 3. Application Architecture

The application consists of:

- FastAPI backend.
- PostgreSQL database.
- Redis cache.
- RabbitMQ message broker.
- Transactional outbox publisher.
- Asynchronous event consumer.
- Outbox metrics exporter.
- Database migration Job.
- RabbitMQ topology initialization Job.

The application uses the transactional outbox pattern to coordinate
database transactions and asynchronous event publication.

The consumer uses event identifiers to support idempotent processing.

## 4. Kubernetes Infrastructure

The local Kubernetes environment consists of:

- One control-plane node.
- Two worker nodes.
- Cilium networking and network policy enforcement.
- Gateway API for application ingress.
- MetalLB for local load balancer address allocation.
- Local-path persistent storage.
- Metrics Server for resource metrics and HPA.

Cluster infrastructure provisioning remains outside the ownership
boundary of the application GitOps overlays.

## 5. GitOps Application Boundaries

Three independent Kustomize overlays define the intended
Argo CD application boundaries.

| Application | Source path | Resources |
|---|---|---:|
| platform-bootstrap-local | k8s/overlays/local/bootstrap | 2 |
| order-platform-local | k8s/overlays/local/order-platform | 43 |
| observability-local | k8s/overlays/local/observability | 46 |

Total desired resources: 91.

The bootstrap application owns the two platform namespaces.

The order-platform application owns the application workloads,
configuration, networking, scaling and initialization resources.

The observability application owns the monitoring workloads,
configuration, networking and discovery permissions.

Four observability-owned RBAC resources are intentionally located
in the order-platform namespace.

## 6. Continuous Integration

The application CI pipeline performs:

1. Python dependency validation.
2. Ruff linting and formatting checks.
3. Automated tests and coverage enforcement.
4. Container image building.
5. Trivy vulnerability scanning.
6. GHCR image publication.
7. Cosign image signing and verification.
8. CycloneDX SBOM generation and attestation.

Application workloads reference an approved immutable image digest.

Image signature verification in CI does not currently provide
admission-time signature enforcement in Kubernetes.

## 7. Planned Continuous Delivery

Argo CD will reconcile the desired Kubernetes configuration
stored in Git with the actual cluster state.

Initial adoption will use:

- Manual synchronization.
- Client-side apply.
- Automated pruning disabled.
- Automated self-healing disabled.
- Forced resource replacement disabled.
- Shared resource ownership protection enabled.

Automated synchronization, self-healing, pruning and rollback
will be introduced through controlled operational tests.

## 8. Synchronization Dependencies

The bootstrap application must be synchronized before dependent
applications are adopted.

Required external Secrets must be available before dependent
workloads are synchronized.

Sync waves provide ordering within an individual Argo CD
application synchronization operation.

Sync waves alone do not guarantee ordering across independent
Argo CD applications.

## 9. Observability

The observability platform consists of:

- Prometheus for metrics.
- Grafana for visualization.
- Loki for logs.
- Alloy for log collection.
- OpenTelemetry Collector for trace collection.
- Tempo for distributed trace storage.

The existing platform supports application metrics, asynchronous
processing metrics, centralized logs and distributed traces.

Argo CD monitoring and GitOps-specific alerting will be added
after the controller is installed.

## 10. Security Boundaries

- Application Secrets are provisioned outside Git.
- Secret files are stored outside the repository.
- Network policies enforce explicit communication boundaries.
- Application containers use non-root execution and hardened
  security contexts.
- Git ignore rules protect local credentials and audit artifacts.
- Application images are referenced by immutable digests.

## 11. Known Limitations

- Local persistent storage is node-dependent.
- Persistent volume retention is not a substitute for backups.
- Stateful services are not highly available.
- Local Gateway endpoints use HTTP.
- Nine third-party infrastructure image references use tags.
- Kubernetes admission-time signature verification is not implemented.
- Argo CD reconciliation has not yet been tested.
- AWS-specific configuration is deferred.

## 12. Future Architecture

Future work includes:

- Argo CD operational validation.
- GitOps release and rollback exercises.
- Drift detection and recovery.
- Synchronization failure testing.
- GitOps security and disaster recovery.
- AWS infrastructure provisioning with Terraform and Ansible.
- Cloud-specific Kubernetes deployment configuration.

## AppProject Security Boundaries

Dedicated AppProjects separate namespace bootstrap, business
workloads, and observability deployment authority.

The default project is restricted.

The observability cross-namespace authorization boundary is
documented as an explicit architectural limitation.

- [AppProject security architecture](appproject-security.md)
- [ADR-003](../decisions/ADR-003-appproject-security-boundaries.md)
- [Functional acceptance](../acceptance/gitops/argocd-appproject-security.md)

## Declarative Application Registration

Three persistent Applications establish separate bootstrap,
Order Platform and observability reconciliation boundaries.

The Applications track main with manual synchronization and
FailOnSharedResource=true.

The complete desired inventory contains 91 unique resource
identities across the three Applications.

Application registration does not initiate workload adoption
or synchronization.

- [Application architecture](application-architecture.md)
- [Application acceptance](../acceptance/gitops/argocd-application-architecture.md)
- [Registration and adoption decision](../decisions/ADR-004-application-registration-and-adoption.md)

## Controlled Existing Workload Adoption

The initial adoption strategy uses sequential manual synchronization
and client-side apply against an explicitly approved Git revision.

Preparation validated 91 existing resources across the bootstrap,
order-platform and observability Applications.

Actual synchronization and post-sync runtime preservation require
separate acceptance.

- [Workload adoption acceptance](../acceptance/gitops/argocd-workload-adoption.md)
- [ADR-005: Controlled workload adoption](../decisions/ADR-005-controlled-workload-adoption.md)


## Initial Manual Synchronization Results

Phase 15.13.9 completed controlled initial synchronization of
all three local Applications.

- Bootstrap: 2/2 resources adopted.
- Order Platform: 43/43 resources adopted.
- Observability: 46/46 resources adopted.
- Total: 91/91 existing desired resources tracked.
- All three Applications: Healthy and Synced.
- Native Argo CD differences: zero.
- Synchronization policy: Manual.

Original resource identities, substantive configuration, storage
bindings and observed workload identities were preserved.

See the [initial manual synchronization acceptance](../acceptance/gitops/argocd-initial-manual-synchronization.md)
for the actual execution results, preservation checks and
operational limitations.
