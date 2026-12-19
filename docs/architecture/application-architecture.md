# GitOps Application Architecture

## Overview

Phase 15.13.7 establishes three persistent Argo CD Applications
for the existing Kubernetes deployment of the DevOps Order Platform.

The architecture separates platform bootstrap, business workloads
and observability while retaining their dedicated AppProject
security boundaries.

## Application Architecture

    GitHub repository: main
              |
       Argo CD controller
              |
       Dedicated AppProjects
              |
       Three Applications
              |
       Three Kustomize overlays
              |
       Existing Kubernetes resources

## Application Inventory

| Application | Project | Destination namespace | Resources |
|---|---|---|---:|
| platform-bootstrap-local | platform-bootstrap | order-platform | 2 |
| order-platform-local | order-platform | order-platform | 43 |
| observability-local | observability | observability | 46 |

All Applications exist in the argocd namespace.

The approved repository is:

    https://github.com/yeyintphyoo/devops-order-platform.git

The approved destination server is:

    https://kubernetes.default.svc

The target revision is main.

## Resource Ownership Design

The bootstrap overlay defines two Namespace resources.

The Order Platform overlay defines 43 resources within the
order-platform namespace.

The observability overlay defines 46 resources, including 42
resources within observability and four cross-namespace RBAC
resources within order-platform.

The four cross-namespace resources provide the existing Alloy
and Prometheus discovery permissions.

The complete desired resource inventory contains 91 unique
identities without duplicate Application ownership assignments.

This is the intended ownership design, not evidence that Argo CD
has already adopted or synchronized those resources.

## Synchronization Strategy

Application registration and workload synchronization are
separate lifecycle operations.

All three Applications are registered with manual synchronization
and FailOnSharedResource=true.

Automated synchronization, self-healing, automated pruning,
Force and Replace options are absent.

Cascading deletion finalizers are absent.

Shared-resource protection is configured but has not yet been
exercised through an actual synchronization operation.

## Security Boundaries

Each Application explicitly references its dedicated AppProject.

The default project remains restricted.

AppProjects constrain approved source repositories, destinations
and resource permissions.

Repository CI additionally enforces exact source paths and
Application specifications.

CI source-path validation must not be confused with a native
AppProject source-path authorization mechanism.

## Continuous Integration

The existing Kubernetes overlay validator now invokes a dedicated
Argo CD configuration validator.

The extended validation covers:

- Four exact AppProject policies.
- Three exact Application specifications.
- Application-to-AppProject relationships.
- Manual synchronization safety.
- Shared-resource protection configuration.
- Absence of cascading deletion finalizers.
- Authorization coverage for all 91 rendered resources.
- Four approved cross-namespace RBAC exceptions.

The security test suite contains three positive tests and twenty
negative tests.

All 23 tests passed locally before Application registration.

The GitHub Actions workflow is extended to execute both
configuration validation and the security test suite.

Remote CI execution for this implementation is a publication gate.

## Runtime Registration

The Applications were registered without requesting synchronization.

Initial reconciliation resolved the approved baseline commit:

    4e1bcdc790126044c9f07b6ac8b61f60d728b22b

All three Applications reported Healthy and OutOfSync.

The controller reported all 91 expected resource identities,
with no Unknown resource comparison states or Application
conditions in the accepted snapshots.

No synchronization operation or history was observed.

## Runtime Preservation

The accepted runtime regression evidence confirms:

- Three Ready Kubernetes nodes.
- Twenty-four preserved Pod runtime identities.
- Twenty-two Running Pods.
- Two successfully completed initialization Job Pods.
- Seven preserved PVC and PV bindings.
- Thirty-one Kubernetes NetworkPolicies.
- Six CiliumNetworkPolicies.
- Four unchanged AppProject specifications.
- Preserved Argo CD RBAC and Helm revision 5.
- Healthy backend and Grafana endpoints.
- Six healthy Prometheus scrape targets.

## Application Generation Semantics

The installed Application CRD does not enable a separate
status subresource.

Main-resource status updates can therefore increment
metadata.generation without changing spec.

Four captured checkpoints preserved the Application UIDs,
specifications and non-status substantive fields.

After initial reconciliation, the observed status differences
were reconciliation timestamp updates.

Generation-aware acceptance checks identity and specification
preservation rather than requiring a constant generation.

## Adoption Boundary

This phase establishes Application registration and comparison.

It does not establish successful workload adoption, synchronization,
automated reconciliation, pruning or rollback.

The OutOfSync differences must be analyzed in the existing
workload adoption phase before manual synchronization.

## Related Documentation

- [GitOps architecture](gitops-architecture.md)
- [AppProject security](appproject-security.md)
- [Application definitions](../../gitops/applications/README.md)
- [Application acceptance](../acceptance/gitops/argocd-application-architecture.md)
- [Registration and adoption decision](../decisions/ADR-004-application-registration-and-adoption.md)

## Existing Workload Adoption

The three persistent Applications have completed workload adoption
preparation without establishing live Argo CD resource tracking.

The controlled execution sequence is:

1. platform-bootstrap-local: 2 resources.
2. order-platform-local: 43 resources.
3. observability-local: 46 resources.

Each Application requires an independent synchronization acceptance
gate.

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
