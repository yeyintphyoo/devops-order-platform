# ADR-005: Controlled Existing Workload Adoption

## Status

Accepted for adoption preparation.

Execution is deferred to Phase 15.13.9.

## Context

The DevOps Order Platform already runs on Kubernetes.

Three declarative Argo CD Applications have been registered
without synchronizing their workloads.

The Applications compare 91 existing resources against the
approved Git configuration.

All three Applications are Healthy and OutOfSync.

Existing resources are not yet tracked by Argo CD.

The platform contains persistent databases, messaging services,
completed initialization Jobs, HPA-managed workloads and
observability services.

An uncontrolled synchronization could introduce unnecessary
resource replacement, field-management changes or workload
disruption.

## Decision

Adopt existing resources in place through sequential manual
Argo CD synchronization using client-side apply.

Use an explicitly approved Git revision.

Preserve the existing Application security boundaries and
annotation-based resource tracking configuration.

Keep automated synchronization, self-healing, pruning, Force,
Replace and server-side apply disabled during initial adoption.

Retain FailOnSharedResource=true.

## Considered Alternatives

### Option A: Controlled Client-Side Apply

Advantages:

- Matches the existing declarative deployment history.
- Uses the existing last-applied configuration.
- Passed server dry-run validation for all 91 resources.
- Tracking-aware prediction preserved normalized resource
  payloads, resource identities and Pod templates.

Limitations:

- Depends on the correctness of historical apply records.
- Does not provide the same field ownership model as
  server-side apply.
- Dry-run acceptance does not guarantee actual sync behavior.

Decision: Selected.

### Option B: Server-Side Apply

Advantages:

- Explicit Kubernetes field management.
- Supports more advanced field ownership workflows.

Limitations:

- Introduces a field-management migration.
- Field conflicts were observed during earlier preparation.
- Requires separate ownership and conflict-resolution testing.

Decision: Deferred.

### Option C: Replace or Recreate Resources

Advantages:

- May be appropriate for explicitly planned replacement
  workflows involving immutable configuration changes.

Limitations:

- Risks workload interruption and identity changes.
- May affect completed Jobs and persistent storage.
- Unnecessary for the accepted adoption differences.

Decision: Rejected for initial adoption.

## Execution Sequence

1. platform-bootstrap-local: two resources.
2. order-platform-local: 43 resources.
3. observability-local: 46 resources.

Each synchronization requires an independent acceptance gate.

No subsequent Application may be synchronized after an
unexpected failure until the failure is classified and a
recovery decision is approved.

## Storage and Controller Safety

Preserve:

- Existing resource UIDs.
- PersistentVolumeClaim and PersistentVolume bindings.
- PV Retain reclaim policies.
- StatefulSet PVC retention policies.
- Resource-level Prune=false and Delete=false options.
- Completed database migration and messaging topology Jobs.
- HPA control of backend replicas.
- Existing workload Pod templates.
- External Secret management boundaries.

## Consequences

Initial adoption is deliberately separated from automated
GitOps reconciliation.

The platform remains manually synchronized until initial
adoption and runtime regression checks are accepted.

Future automation, self-healing, pruning and server-side apply
require separate acceptance decisions.

The selected approach minimizes predicted configuration changes
but does not eliminate synchronization risk.

Argo CD synchronization is not atomic. A failed operation may
have partially applied resources.

## Acceptance Evidence

See the
[existing workload adoption acceptance](../acceptance/gitops/argocd-workload-adoption.md).

The accepted preparation baseline is:

    62b75b0d37653704ea296b30e6075958911221ac

Any later documentation-only revision must be verified to
preserve the approved deployment configuration before it can
be selected for synchronization.
