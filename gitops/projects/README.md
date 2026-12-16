# Argo CD AppProject Security Boundaries

## Purpose

This directory defines declarative AppProject authorization boundaries
for the DevOps Order Platform local Kubernetes environment.

The projects restrict source repositories, deployment destinations,
and directly managed Kubernetes resource kinds.

## Project Inventory

| Project | Purpose | Desired resources |
| --- | --- | ---: |
| default | Restricted fallback project | 0 |
| platform-bootstrap | Approved namespace foundations | 2 |
| order-platform | Business application workloads | 43 |
| observability | Observability workloads and discovery RBAC | 46 |

The current workload ownership baseline contains 91 desired resources.

## Approved Source and Destination

The workload projects authorize the following Git repository:

    https://github.com/yeyintphyoo/devops-order-platform.git

The approved Kubernetes destination is:

    https://kubernetes.default.svc

No wildcard source repositories or destination namespaces are authorized.

## Platform Bootstrap

The bootstrap project authorizes only two named cluster-scoped resources:

- Namespace/order-platform
- Namespace/observability

The installed AppProject CRD supports resource-name restrictions for
cluster-scoped resources.

Namespaced resource management is prohibited.

## Order Platform

The Order Platform project authorizes 11 namespaced resource kinds
within the order-platform namespace.

Cluster-scoped resource management is prohibited.

Direct Secret and RBAC resource management are not authorized.

## Observability

The observability project authorizes 12 namespaced resource kinds
across the observability and order-platform namespaces.

The order-platform destination is required for four existing
discovery RBAC resources:

- Role/alloy-discovery
- Role/prometheus-discovery
- RoleBinding/alloy-discovery
- RoleBinding/prometheus-discovery

Alloy requires read-only Pod discovery.

Prometheus requires read-only Service, Pod and EndpointSlice discovery.

The existing discovery Roles grant get, list and watch permissions
without wildcard or Secret permissions.

## Cross-Namespace Authorization Limitation

The installed AppProject schema supports API group and kind
restrictions for namespaced resources, but does not support
individual namespaced resource names or per-namespace kind allowlists.

Consequently, all permitted observability resource kinds can
potentially be managed in either authorized destination namespace.

This broader authorization boundary preserves the existing workload
ownership architecture for initial GitOps adoption.

A dedicated discovery access project or additional admission
policies may provide stronger separation in the future.

## Default Project

The default project is retained but configured without source
repository or destination authorization.

Cluster-scoped and namespaced resource management are prohibited.

## Administrative Ownership

AppProjects are managed through controlled Kubernetes administration.

The workload projects do not authorize direct management of
AppProject, Application or ApplicationSet resources.

Existing Argo CD RBAC policies remain separately managed through
the Argo CD bootstrap configuration.

## Validation

Render the declarative project configuration:

```bash
kubectl kustomize gitops/projects
```

Perform server-side schema validation without persistence:

```bash
kubectl apply --dry-run=server --validate=strict -k gitops/projects
```

Rendering and dry-run validation do not establish runtime
authorization enforcement.

## Deployment Strategy

Deploy and validate the three dedicated workload projects first.

Verify that no existing Applications or ApplicationSets depend
on the default project before restricting it in place.

Do not delete the default project.

Application creation and existing workload adoption are separate
engineering phases.

## Security Boundaries

AppProject authorization is not a complete security sandbox.

Repository path restrictions, workload field restrictions,
indirect Secret consumption, RBAC privilege escalation prevention
and image admission require additional security controls.

The current manifests represent the intended local authorization
configuration. Functional enforcement must be established through
positive and negative acceptance testing.

## Implementation Acceptance

Phase 15.13.6 established and validated the AppProject security
foundation.

Temporary acceptance Applications were removed without requesting
synchronization of existing workloads.

See the following documents for the accepted architecture,
authorization test results, and known limitations:

- [Security architecture](../../docs/architecture/appproject-security.md)
- [Functional acceptance](../../docs/acceptance/gitops/argocd-appproject-security.md)
- [ADR-003](../../docs/decisions/ADR-003-appproject-security-boundaries.md)
