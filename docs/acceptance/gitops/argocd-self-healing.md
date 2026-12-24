# Argo CD Automated Self-Healing Acceptance

## Acceptance status

- Phase: 15.13.12 — Automated Self-Healing
- Technical acceptance date: 2026-12-25
- Status: Accepted
- Approved implementation revision: `adfd4fafd89475b63584e4f830a1776bf10f1858`

## Objective

Validate automatic reconciliation of live-state drift independently
of Git revision changes, then introduce self-healing through controlled
production adoption.

## Controller configuration

| Setting | Observed value |
|---|---|
| Argo CD version | v3.6.4 |
| Reconciliation interval | 120 seconds |
| Reconciliation jitter | 60 seconds |
| Explicit self-healing overrides | None detected |

No controller timing or reconciliation settings were modified.

## Isolated functional experiment

A temporary Namespace, restricted AppProject, Application and ConfigMap
were created exclusively for self-healing testing.

The Application was pinned to immutable fixture revision `a50b54a`.

Automated synchronization was enabled while automatic pruning and
self-healing were initially disabled.

The initial synchronization succeeded automatically.

## Functional acceptance results

| Experiment | Accepted result |
|---|---|
| Live drift detection | OutOfSync detected |
| Self-healing disabled | Drift persisted for 213 seconds |
| Synchronization while disabled | No additional operation |
| Recovery after enabling self-healing | 2 seconds observed |
| Independent recovery trial 1 | 2 seconds observed |
| Independent recovery trial 2 | 3 seconds observed |

All three recovery operations succeeded and were initiated automatically.

The original ConfigMap UID, resource tracking identity and immutable
Git revision were preserved.

Neither repeated recovery required a new Git commit, Application
policy change or manual synchronization.

Recovery times are observed measurements, not guaranteed production
recovery objectives.

The disabled experiment established persistence during the measured
observation window rather than an indefinite guarantee.

## Production adoption

Production self-healing was explicitly authorized for observability-local
only and accepted through protected PR #4.

| Application | Synchronization | Self-heal | Auto prune |
|---|---|---|---|
| observability-local | Automated | Enabled | Disabled |
| order-platform-local | Manual | Disabled | Disabled |
| platform-bootstrap-local | Manual | Disabled | Disabled |

The approved observability synchronization policy is:

    syncPolicy:
      automated:
        enabled: true
        prune: false
        selfHeal: true
        allowEmpty: false
      syncOptions:
        - FailOnSharedResource=true

The security validator permits the exact approved policy only for
observability-local.

All 28 security policy tests and complete GitOps configuration
validation passed.

## Protected activation

The implementation was merged through protected main following
successful required GitOps CI checks.

Post-merge CI succeeded before production activation.

Native Argo CD comparison confirmed zero differences across all
three production Applications.

A Kubernetes server-side dry run verified that only the selfHeal
field changed from false to true.

The approved live Application policy was then applied declaratively.

No unexpected synchronization operations were observed.

No intentional production drift was introduced. Functional recovery
was demonstrated using the disposable laboratory.

## Production preservation

| Verification | Accepted result |
|---|---|
| Production Applications | 3/3 Synced and Healthy |
| Original managed resource identities | 91/91 |
| Unique tracking identities | 91/91 |
| Production deletion protections | 9/9 |
| Persistent volumes | 7/7 Bound and Retain |
| Kubernetes nodes | 3/3 Ready |
| Workload health | All inspected Pods Ready or Completed |
| Native Argo CD differences | Zero |
| Business service endpoints | 4/4 HTTP 200 |

Resource ownership distribution remained unchanged:

| Application | Resources |
|---|---:|
| observability-local | 46 |
| order-platform-local | 43 |
| platform-bootstrap-local | 2 |
| Total | 91 |

## Cleanup and evidence

All temporary Kubernetes lab resources, Git fixture branches and
implementation worktrees were removed.

Functional and production acceptance evidence was checksummed and
preserved in a private durable archive outside the repository.

Raw operational evidence and credentials are not published.

## Operational boundaries

Self-healing is authorized only for observability-local.

Manual changes to managed observability resources may be automatically
reverted to their Git-defined desired state.

Operational configuration changes should follow the protected Git
pull request workflow.

Automatic pruning remains disabled.

Expansion of automation to other Applications requires separate
authorization and policy validation.
