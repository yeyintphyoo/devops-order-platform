# Argo CD Existing Workload Adoption Acceptance

## Phase

Phase 15.13.8 — Existing Workload Adoption Preparation

## Objective

Prepare existing Kubernetes resources for controlled adoption by
Argo CD without replacing workloads, rerunning completed Jobs,
changing persistent storage bindings, or disrupting application
availability.

Actual synchronization is reserved for Phase 15.13.9.

## Approved Workload Baseline

- Repository: yeyintphyoo/devops-order-platform
- Branch: main
- Revision: 62b75b0d37653704ea296b30e6075958911221ac
- Resource tracking: annotation
- Apply strategy: client-side apply
- Synchronization: manual

## Application Inventory

| Application | Resources | Preparation health | Preparation sync |
|---|---:|---|---|
| platform-bootstrap-local | 2 | Healthy | OutOfSync |
| order-platform-local | 43 | Healthy | OutOfSync |
| observability-local | 46 | Healthy | OutOfSync |
| Total | 91 | | |

All 91 desired resource identities matched existing live resources.

No Secret objects were included in the adoption inventory.

## Existing Resource Ownership

- Existing live resources captured: 91/91
- Existing resource UIDs recorded: 91/91
- Untracked resources: 91/91
- Unexpected Argo CD tracking identities: 0
- Explicit resource installation IDs: 0
- Helm ownership indicators: 0
- Resources with owner references: 0
- Duplicate resource identities: 0

These observations apply to the approved resource inventory.
They do not establish exclusive Kubernetes field ownership.

## Native Difference Classification

The native Argo CD comparison identified the following additions
across all 91 resources:

- argocd.argoproj.io/sync-wave
- argocd.argoproj.io/tracking-id

No native removal or other change operation was detected.

The historical last-applied comparison identified 82 ordinary
resources and nine protected resources.

The nine protected resources already contained the required
protection annotations in their live configuration, although
those annotations were absent from their historical last-applied
configuration.

## Tracking-Aware Apply Prediction

Client-side apply with server dry-run validation was performed
for all three approved overlays.

| Acceptance check | Result |
|---|---:|
| Candidate overlays | 3/3 |
| Predicted resource identities preserved | 91/91 |
| Expected tracking annotations | 91/91 |
| Updated last-applied records | 91/91 |
| Remaining normalized resource payloads preserved | 91/91 |
| Pod templates preserved | 15/15 |
| Protected resource annotations preserved | 9/9 |
| Completed Job specifications preserved | 2/2 |
| Unexpected predicted configuration changes | 0 |

Tracking-aware candidate manifests were generated outside the
repository and were not persistently applied.

The prediction is not equivalent to execution of the complete
Argo CD synchronization engine.

## Persistent Storage Protection

The storage acceptance established:

- PersistentVolumeClaims: seven Bound.
- PersistentVolumes: seven Bound.
- PV reclaim policies: seven Retain.
- Claim-to-volume binding and claim UID verification: 7/7.
- StatefulSet PVC retention policies: 3/3 Retain/Retain.

The following nine desired resources have explicit Argo CD
protection annotations:

| Resource kind | Count |
|---|---:|
| Namespace | 2 |
| StatefulSet | 3 |
| PersistentVolumeClaim | 4 |

Required options:

    argocd.argoproj.io/sync-options: Prune=false,Delete=false

These options were verified in the desired, live and predicted
configurations.

Storage retention controls are not substitutes for backups,
restore testing or disaster recovery.

## Completed Job Preservation

The existing completed Jobs are:

- database-migration
- rabbitmq-topology-init

Both Job identities and specifications were preserved during
preparation.

Both Jobs had completed successfully, with no active execution,
live hook annotation or TTL cleanup configuration observed.

The candidate prediction did not require Job replacement.

Actual Job execution preservation must be verified after sync.

## HPA Preservation

The backend Deployment omits spec.replicas in its desired
configuration and historical last-applied configuration.

The HPA manages backend replica scaling with:

- Minimum replicas: 2
- Maximum replicas: 6
- CPU utilization target: 70%

The preparation acceptance observed two backend replicas and
two ready replicas.

The existing backend UID and Pod template were preserved.

## Validation Incidents

### ADOPTION-001 — Native Diff Extraction

The initial evidence extraction incorrectly assumed unified diff
format.

The native Argo CD output used traditional diff operations.

The corrected parser validated all 91 resource comparisons,
including exact synchronization wave and tracking additions.

Status: Closed.

### ADOPTION-002 — Historical Protection Annotation Assertion

The initial acceptance incorrectly required all non-wave desired
annotations to match historical last-applied annotations.

Nine protected resources contained protection annotations in
their live and desired configurations but not in the historical
last-applied record.

The corrected four-state comparison verified that all nine
protection values were preserved in the candidate prediction.

Status: Closed.

Original diagnostic evidence was retained.

Neither incident required modification of the running workloads.

## Controlled Synchronization Plan

| Sequence | Application | Resources | Cumulative tracking |
|---|---|---:|---:|
| 1 | platform-bootstrap-local | 2 | 2 |
| 2 | order-platform-local | 43 | 45 |
| 3 | observability-local | 46 | 91 |

Each Application requires an independent acceptance gate before
the next Application may be synchronized.

Synchronization controls:

- Manual synchronization.
- Explicit approved Git revision.
- Client-side apply.
- FailOnSharedResource=true.
- No automated synchronization or self-healing.
- No pruning, Force, Replace or server-side apply.
- No parallel Application synchronization.
- No automatic rollback or automatic retry after failure.

Unexpected ownership, resource replacement, workload rollout,
Job execution, storage binding changes or service degradation
require suspension of subsequent synchronization operations.

A failed synchronization may have partially applied resources.

## Final Preparation Acceptance

The final read-only preparation inspection confirmed:

- Persistent Application identities preserved: 3/3.
- Existing resource UIDs preserved: 91/91.
- Existing resources remain untracked: 91/91.
- Protected resource annotations preserved: 9/9.
- Applications remain Healthy and OutOfSync.
- No observed synchronization operation or history.
- Persistent ApplicationSets: 0.

## Acceptance Boundary

Preparation and apply prediction are accepted.

Actual synchronization, tracking establishment and post-sync
runtime preservation are not yet accepted.

Execution authorization remains false until the Phase 15.13.9
preflight and explicit synchronization decision.

## Related Documentation

- [Application architecture](../../architecture/application-architecture.md)
- [GitOps architecture](../../architecture/gitops-architecture.md)
- [Application registration acceptance](argocd-application-architecture.md)
- [ADR-005: Controlled workload adoption](../../decisions/ADR-005-controlled-workload-adoption.md)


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

See the [initial manual synchronization acceptance](argocd-initial-manual-synchronization.md)
for the actual execution results, preservation checks and
operational limitations.
