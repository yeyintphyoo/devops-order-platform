# Argo CD Synchronization Phases, Waves and Hooks

## Phase 15.13.14

Status: Technical acceptance completed.

## Objective

Validate synchronization dependency ordering, hook lifecycle,
failure blocking and recovery using an isolated Kubernetes laboratory.

All experiments were restricted to disposable resources. Existing
production initialization Jobs and synchronization waves were not modified.

## Laboratory boundaries

- Namespace: gitops-sync-order-lab
- Application: sync-order-lab
- AppProject: sync-order-lab-project
- Synchronization policy: manual
- Git delivery: isolated temporary branch
- Initial resource permission: ConfigMap only
- Extended resource permission: ConfigMap and batch/Job only

Production automation, pruning and self-healing policies remained unchanged.

## Synchronization wave verification

| Resource | Wave | Observed order |
|---|---:|---:|
| wave-foundation | -2 | 1 |
| wave-configuration | 0 | 2 |
| wave-dependent | 2 | 3 |

Kubernetes API creation events established the exact resource creation
sequence independently of Argo CD CLI output.

The observed inter-wave intervals were two seconds each.
The synchronization completed in four seconds.

These timings are observations from the local laboratory, not
production performance guarantees.

Original resource identities, tracking annotations and payloads
were preserved.

## Synchronization phase verification

| Resource | Phase | Wave |
|---|---|---:|
| hook-presync | PreSync | 5 |
| hook-sync | Sync | -1 |
| hook-sync-marker | Sync | 1 |
| hook-postsync | PostSync | -5 |

The PreSync Job completed successfully before the Sync hook.
The Sync hook completed before application of the main Sync marker.
The PostSync Job executed after successful main synchronization.

The successful hook synchronization completed in 46 seconds.

The experiment demonstrated that synchronization phases take
precedence over numerical wave ordering.

## Hook execution security

Hook Jobs used an existing immutable backend container image.

The disposable Jobs were configured with:

- Non-root execution.
- RuntimeDefault seccomp profile.
- Disabled privilege escalation.
- Read-only container root filesystem.
- Dropped Linux capabilities.
- Disabled automatic service account token mounting.
- Explicit CPU and memory limits.
- Bounded execution deadlines.
- No production database or application credentials.

## Failed prerequisite verification

A disposable PreSync Job was configured to terminate with exit code 1.

The failed synchronization operation was independently verified.

Acceptance results:

- PreSync failure detected.
- Main Sync marker update blocked.
- Existing Sync hook identity preserved.
- Existing PostSync hook identity preserved.
- Existing ConfigMap identities and payloads preserved.
- Production Applications unaffected.

## Hook deletion policy verification

| Policy | Functional result |
|---|---|
| BeforeHookCreation | Original named hook replaced |
| HookFailed | Failed replacement hook automatically removed |
| HookSucceeded | Successful hook Jobs automatically removed |

Kubernetes Job watch events independently established creation,
completion or failure, and deletion of the lifecycle probes.

## Successful recovery

The successful PreSync command was restored in the final fixture revision.

The previously blocked marker update was applied successfully.
All three synchronization phases completed successfully.
All successful hook Jobs were automatically removed.

The four original disposable ConfigMap identities were preserved.

## Evidence verification and recovery

The initial wave experiment revealed verification-script issues involving
collection resource versions, tracking-ID formatting and shell syntax.

The verification procedure was corrected without repeating the original
successful synchronization.

Private evidence preserves the original experiment and its recovery
records for traceability.

## Production preservation

| Verification | Result |
|---|---|
| Original managed resource identities | 91/91 preserved |
| Unique resource tracking identities | 91/91 preserved |
| Deletion-protected resources | 9/9 preserved |
| Persistent volumes | 7/7 Bound and Retain |
| Kubernetes nodes | 3/3 Ready |
| StatefulSets | 3/3 Ready |
| Initialization Jobs | 2/2 completed |
| Native Argo CD differences | Zero |
| Business service endpoints | HTTP 200 |

All three production Applications remained Synced and Healthy.
Their original identities, specifications and synchronization
operations were preserved.

## Final production synchronization policy

| Application | Automated sync | Self-healing | Automated pruning |
|---|---|---|---|
| platform-bootstrap-local | Disabled | Disabled | Disabled |
| order-platform-local | Disabled | Disabled | Disabled |
| observability-local | Enabled | Enabled | Disabled |

No production hook adoption or automation policy change was
authorized or performed in this phase.

## Laboratory cleanup

The temporary Application was deleted without cascading deletion.
Disposable resources, AppProject and namespace were explicitly removed.

All five fixture revisions were archived, including the original
Git commit history.

The temporary Git branch and linked worktree were removed.
Protected main and repository cleanliness were preserved.

## Evidence preservation

Detailed Kubernetes API captures, synchronization operations,
hook lifecycle events, Git fixtures and acceptance checksums
are retained in a private durable evidence archive.

Private evidence, credentials and operational snapshots are
not published in the repository.

## Conclusion

Synchronization wave ordering, synchronization phases, failed
prerequisite blocking, hook lifecycle policies and successful
recovery have been functionally accepted.

The production platform remains unchanged.

## Accepted technical revision

b606f67beb517f3e2db39a0c571d42d527f1c544
