# ADR-003: AppProject Security Boundaries

## Status

Accepted for the current local GitOps foundation.

## Context

The DevOps Order Platform contains three independently rendered
Kustomize overlays:

- Platform bootstrap: 2 resources.
- Order platform: 43 resources.
- Observability: 46 resources.

The observability overlay includes four discovery-related RBAC
resources in the order-platform namespace.

Argo CD AppProjects provide repository, destination, and resource
authorization boundaries.

However, namespaced resource-kind permissions are not independently
scoped to each authorized destination namespace.

## Decision Drivers

- Restrict the default AppProject.
- Avoid wildcard repository and destination permissions.
- Separate bootstrap, business, and observability authority.
- Preserve the existing rendered resource ownership model.
- Avoid unnecessary workload changes during GitOps preparation.
- Support controlled adoption of existing Kubernetes resources.
- Document residual authorization risks.

## Considered Options

### Option A: Preserve Existing Overlay Ownership

Create three dedicated AppProjects and retain the existing
resource ownership distribution.

| Domain | Resources |
|---|---:|
| Bootstrap | 2 |
| Order platform | 43 |
| Observability | 46 |

Advantages:

- No changes to existing workload overlays.
- Clear application-domain ownership.
- Minimal disruption during GitOps preparation.

Disadvantages:

- Observability requires two destination namespaces.
- Permitted resource kinds may be authorized in either namespace.
- Strict per-namespace resource-kind isolation is not achieved.

### Option B: Transfer Discovery RBAC to the Business Application

Move the four cross-namespace RBAC resources into the
order-platform overlay.

| Domain | Resources |
|---|---:|
| Bootstrap | 2 |
| Order platform | 47 |
| Observability | 42 |

Advantages:

- Observability can use a single destination namespace.
- Stronger namespace separation.

Disadvantages:

- Business application ownership includes monitoring access.
- Existing overlay ownership must change.
- Coordination is required during adoption and future updates.

### Option C: Dedicated Discovery Access Project

Move the four cross-namespace RBAC resources into a dedicated
access-management application and project.

| Domain | Resources |
|---|---:|
| Bootstrap | 2 |
| Order platform | 43 |
| Observability | 42 |
| Discovery access | 4 |

Advantages:

- Explicit discovery-access ownership.
- Narrower observability deployment authority.
- Improved separation of responsibilities.

Disadvantages:

- Additional Application and AppProject management.
- Additional lifecycle and dependency coordination.
- More configuration and acceptance testing.

## Decision

Select Option A for the current GitOps foundation.

Create the following AppProjects:

- default
- platform-bootstrap
- order-platform
- observability

Restrict the default project to have no deployment authority.

Use exact source repository and cluster destination permissions.

Use named cluster resource restrictions for namespace bootstrap
and explicit namespaced resource-kind allowlists for workloads.

Keep AppProject administration separate from workload Applications.

## Consequences

The existing 91-resource overlay inventory remains unchanged.

The observability project retains a documented cross-namespace
authorization boundary.

AppProject permissions are one security layer and must not be
treated as a complete workload security sandbox.

The current implementation is accepted within the tested scope.

## Validation

Positive Application comparison covered 91 resource identities.

Source and destination tests demonstrated three explicit policy
rejections, with one inconclusive cluster authorization case.

Resource authorization comparison covered 86 expected observations.

No synchronization operation was requested during these tests.

Existing workload, persistent storage, network security, and
business service acceptance checks passed.

## Reconsideration Criteria

Revisit this decision when:

- Independent teams require stronger namespace isolation.
- Additional applications or tenants are introduced.
- Observability receives broader deployment permissions.
- Production security requirements demand narrower authority.
- Admission control and dedicated access-management policies
  are introduced.
- GitOps ownership changes can be performed safely.

## Related Documentation

- [AppProject security architecture](../architecture/appproject-security.md)
- [AppProject security acceptance](../acceptance/gitops/argocd-appproject-security.md)
