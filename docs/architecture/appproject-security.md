# Argo CD AppProject Security Architecture

## 1. Overview

The DevOps Order Platform uses dedicated Argo CD AppProjects
to separate deployment authority between namespace bootstrap,
business workloads, and observability infrastructure.

AppProjects provide application-level authorization boundaries
within Argo CD. They complement Kubernetes RBAC, network policies,
workload security contexts, and external secret management.

They are not a replacement for Kubernetes admission control
or workload-level security enforcement.

## 2. Architecture

    Git Repository
          |
          v
    Argo CD
          |
          +-- Trusted TLS
          +-- Authentication and RBAC
          +-- AppProject authorization
                  |
                  +-- default
                  |     No deployment authority
                  |
                  +-- platform-bootstrap
                  |     Named Namespace resources
                  |
                  +-- order-platform
                  |     Business application workloads
                  |
                  +-- observability
                        Monitoring and telemetry infrastructure

## 3. Project Boundaries

| Project | Responsibility | Resource Authority |
|---|---|---|
| default | Restricted fallback project | No deployment authority |
| platform-bootstrap | Namespace foundation | Two named Namespace resources |
| order-platform | Business application | Eleven namespaced resource kinds |
| observability | Monitoring infrastructure | Twelve namespaced resource kinds |

The three dedicated projects authorize the exact platform Git
repository and the in-cluster Kubernetes API destination.

Wildcard source repositories and wildcard destination namespaces
are not used.

## 4. Source Repository Authorization

Approved repository:

`https://github.com/yeyintphyoo/devops-order-platform.git`

Repository authorization does not restrict individual paths or
revisions within the approved repository.

Repository integrity therefore also depends on Git access controls,
review procedures, and CI validation.

## 5. Destination Authorization

Approved Kubernetes destination:

`https://kubernetes.default.svc`

| Project | Authorized Destination Namespaces |
|---|---|
| default | None |
| platform-bootstrap | order-platform |
| order-platform | order-platform |
| observability | observability, order-platform |

The bootstrap project uses an authorized application destination
while managing explicitly named cluster-scoped Namespace resources.

## 6. Cluster-Scoped Resource Authorization

The platform-bootstrap project permits only:

- Namespace/order-platform
- Namespace/observability

The installed Argo CD version supports named cluster resource
restrictions.

The resource matching implementation evaluates group, kind,
and the configured resource name pattern.

The bootstrap project denies namespaced resources.

The business and observability projects have no cluster-scoped
resource allowlist entries.

## 7. Namespaced Resource Authorization

### Order Platform

| API Group | Kind |
|---|---|
| core | ConfigMap |
| core | Service |
| apps | Deployment |
| apps | StatefulSet |
| autoscaling | HorizontalPodAutoscaler |
| batch | Job |
| cilium.io | CiliumNetworkPolicy |
| gateway.networking.k8s.io | Gateway |
| gateway.networking.k8s.io | HTTPRoute |
| networking.k8s.io | NetworkPolicy |
| policy | PodDisruptionBudget |

### Observability

| API Group | Kind |
|---|---|
| core | ConfigMap |
| core | PersistentVolumeClaim |
| core | Service |
| core | ServiceAccount |
| apps | DaemonSet |
| apps | Deployment |
| cilium.io | CiliumNetworkPolicy |
| gateway.networking.k8s.io | Gateway |
| gateway.networking.k8s.io | HTTPRoute |
| networking.k8s.io | NetworkPolicy |
| rbac.authorization.k8s.io | Role |
| rbac.authorization.k8s.io | RoleBinding |

The core API group is represented by an empty group string
in the actual AppProject manifests.

Neither project directly authorizes Secret resources.

This does not prevent authorized workloads from referencing
existing Secrets.

## 8. Resource Ownership

| Application Domain | Intended Resources |
|---|---:|
| Platform bootstrap | 2 |
| Order platform | 43 |
| Observability | 46 |
| Total | 91 |

The observability inventory contains 42 resources in the
observability namespace and four discovery-related RBAC
resources in the order-platform namespace.

These ownership counts describe the accepted rendered overlays,
not a complete inventory of controller-generated live resources.

## 9. Cross-Namespace Authorization Boundary

The observability project requires access to the order-platform
namespace for monitoring discovery RBAC resources.

AppProject destination and namespaced resource-kind permissions
are evaluated independently.

Consequently, an allowed resource kind may be authorized in
either permitted destination namespace.

For example, the observability project can authorize a Deployment
in the order-platform namespace.

This boundary was confirmed during runtime resource comparison.

The current design preserves the existing overlay ownership model.
It does not provide strict per-namespace resource-kind isolation.

Future improvements may separate discovery RBAC ownership into
the business application or a dedicated access-management project.

## 10. Defense in Depth

AppProject authorization is combined with:

- Argo CD authentication and application RBAC.
- Trusted TLS for administrative access.
- Kubernetes RBAC.
- Kubernetes NetworkPolicies.
- CiliumNetworkPolicies.
- Hardened workload security contexts.
- External management of application Secrets.
- Persistent storage protection policies.

Additional admission policies may be required to constrain
workload fields, Secret references, privileged execution,
RBAC escalation, and resource ownership.

## 11. Administrative Ownership

AppProject definitions remain administrative configuration.

The workload Applications do not manage their own AppProject
authorization boundaries.

AppProject changes require separate administrative review
and deployment.

## 12. Implementation Status

The AppProject security foundation has been implemented and
accepted within the tested scope.

During Phase 15.13.6:

- Four AppProjects were configured.
- The default project was restricted.
- Temporary acceptance Applications were removed.
- Persistent GitOps Applications were not introduced.
- Existing business and observability workloads remained operational.

Resource comparison acceptance is not equivalent to successful
end-to-end synchronization authorization testing.

## 13. Related Documentation

- [AppProject configuration](../../gitops/projects/README.md)
- [GitOps architecture](gitops-architecture.md)
- [Architecture decision](../decisions/ADR-003-appproject-security-boundaries.md)
- [Security acceptance](../acceptance/gitops/argocd-appproject-security.md)
