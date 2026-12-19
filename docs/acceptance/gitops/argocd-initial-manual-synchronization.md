# Argo CD Initial Manual Synchronization

## Phase Identity

- Phase: 15.13.9
- Title: Initial Manual Synchronization
- Technical implementation: Accepted
- Synchronization revision: `bf435b7d76ceca470e05bd233c53b4c9ec164023`
- Final technical verification date: 2026-12-19
- Synchronization policy: Manual

## Objective

Adopt the existing Kubernetes resources into Argo CD management
without replacing resources, changing substantive workload
configuration, or intentionally restarting existing workloads.

## Selected Synchronization Strategy

| Control | Value |
| --- | --- |
| Apply strategy | Client-side apply |
| Resource tracking | Annotation |
| Synchronization | Manual |
| FailOnSharedResource | Enabled |
| Prune | Disabled |
| Force | Disabled |
| Replace | Disabled |
| ServerSideApply | Disabled |
| Automated synchronization | Disabled |
| Self-healing | Disabled |

The controlled synchronization sequence followed the strategy
defined in ADR-005.

## Actual Synchronization Results

| Application | Resources | Operation | Duration | Health | Sync |
| --- | ---: | --- | ---: | --- | --- |
| platform-bootstrap-local | 2 | Succeeded | 0s | Healthy | Synced |
| order-platform-local | 43 | Succeeded | 17s | Healthy | Synced |
| observability-local | 46 | Succeeded | 13s | Healthy | Synced |

The aggregate reported synchronization operation duration was
30 seconds, excluding preparation and verification.

## Resource Ownership Acceptance

| Verification | Result |
| --- | ---: |
| Desired resources | 91 |
| Adopted resources | 91 |
| Unique resource tracking identities | 91 |
| Remaining untracked resources | 0 |
| Preserved resource UIDs | 91 |
| Preserved substantive resource payloads | 91 |
| Protected resources preserved | 9 |
| Cross-Application tracking conflicts in inventory | 0 |

All existing desired resources were adopted in place.

The actual resource changes matched the accepted tracking-aware
apply predictions. Synchronization established the expected
tracking annotations, synchronization waves and updated
last-applied configuration records.

Cross-namespace observability discovery Roles and RoleBindings
remain owned by the Observability Application.

## Runtime Preservation

| Verification | Result |
| --- | ---: |
| Ready Kubernetes nodes | 3/3 |
| Preserved Pod identities | 24/24 |
| Ready running Pods | 22/22 |
| Successful completed Job Pods | 2/2 |
| Additional container restarts observed | 0 |
| Original PVC identities | 7/7 |
| Original PV identities | 7/7 |
| Original storage bindings | 7/7 |
| StatefulSet specifications and revisions preserved | 3/3 |
| Original completed Jobs preserved | 2/2 |
| Backend ready replicas | 2/2 |

Persistent volume reclaim policies and StatefulSet PVC
retention policies remain configured for retention.

The database migration and RabbitMQ topology initialization
Jobs retained their original identities and completion records.

The backend HPA retained its original identity, specification
and replica boundaries.

## GitOps Convergence

| Application | Native diff exit code | Native difference bytes |
| --- | ---: | ---: |
| platform-bootstrap-local | 0 | 0 |
| order-platform-local | 0 | 0 |
| observability-local | 0 | 0 |

All three Applications were Healthy and Synced at the approved
synchronization revision during final technical verification.

## Business Service Acceptance

| Endpoint | HTTP status | Result |
| --- | ---: | --- |
| Backend liveness | 200 | Accepted |
| Backend readiness | 200 | Accepted |
| Product catalog | 200 | Original response preserved |
| Grafana health | 200 | Database healthy |

The product catalog remained identical to the accepted
pre-synchronization response.

## Execution Authorization

Bootstrap synchronization was performed manually by the user
and recorded retrospectively.

Order Platform and Observability synchronization were each
performed after explicit, Application-specific authorization.

No automated synchronization was enabled during adoption.

## Incident and Recovery Summary

| Incident | Classification | Resolution |
| --- | --- | --- |
| SYNC-001 | Expired Argo CD authentication session | Authentication restored |
| SYNC-002 | Management connectivity interruption | Trusted connectivity and repository context restored |
| SYNC-003 | Namespace tracking verification defect | Verification expectations corrected |
| SYNC-004 | Expired authentication during final convergence verification | Authentication restored and convergence verified |

The Observability pre-execution business verification also
required recovery from missing endpoint input and a conflicting
local kubectl alias.

Original failed verification evidence was retained.

No Kubernetes corrective resource changes were required for
these verification and connectivity recoveries.

## Final Acceptance

- Controlled initial synchronization: Accepted.
- Existing workload adoption: Accepted.
- Resource ownership boundaries: Accepted.
- Pod and container identity preservation: Accepted.
- Persistent storage preservation: Accepted.
- Completed Job preservation: Accepted.
- Backend HPA preservation: Accepted.
- GitOps convergence: Accepted.
- Business service preservation: Accepted.

The technical implementation established Argo CD tracking for
all 91 existing desired resources.

## Operational Boundaries

Manual synchronization remains the approved policy.

Automated synchronization, pruning and self-healing are not
enabled by this phase.

Subsequent changes must follow the applicable GitOps review
and synchronization authorization process.

## Limitations

- Runtime acceptance represents point-in-time observations.
- Observed restart counters did not increase; this does not prove
  uninterrupted availability throughout the entire execution period.
- Persistent storage retention is not a substitute for backups
  or disaster recovery testing.
- Fresh functional HPA scaling tests were not performed.
- Comprehensive end-to-end metrics, logging and distributed
  tracing tests were not performed in this phase.
- Resource tracking covers the 91-resource approved inventory,
  not every object in the Kubernetes cluster.

## Related Documentation

- [Workload adoption preparation](argocd-workload-adoption.md)
- [Application architecture acceptance](argocd-application-architecture.md)
- [GitOps architecture](../../architecture/gitops-architecture.md)
- [Application architecture](../../architecture/application-architecture.md)
- [ADR-005: Controlled workload adoption](../../decisions/ADR-005-controlled-workload-adoption.md)
