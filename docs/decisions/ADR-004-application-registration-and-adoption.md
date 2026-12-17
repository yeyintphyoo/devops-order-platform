# ADR-004: Separate Application Registration from Workload Adoption

## Status

Accepted.

## Context

The DevOps Order Platform already runs on Kubernetes.

Its existing workloads, persistent storage and security policies
must be preserved while introducing Argo CD management.

Three dedicated AppProjects and three Kustomize overlays define
the intended Application boundaries.

## Decision

Register three independent declarative Applications:

- platform-bootstrap-local
- order-platform-local
- observability-local

Each Application uses its dedicated AppProject and approved
source overlay.

All Applications track main and use manual synchronization.

Configure FailOnSharedResource=true.

Do not configure automated synchronization, self-healing,
automated pruning, Force, Replace or cascading deletion finalizers.

Separate Application registration, workload adoption and initial
manual synchronization into distinct acceptance phases.

## Alternatives Considered

### Immediate automated synchronization

Rejected for initial adoption because unreviewed differences
could cause unintended workload or configuration changes.

### Single Application for the entire platform

Rejected because it would combine bootstrap, business and
observability lifecycle boundaries.

### Independent Applications with staged adoption

Selected because it preserves the existing AppProject boundaries
and permits controlled analysis before synchronization.

## Consequences

Healthy and OutOfSync is an acceptable transitional state.

Application registration alone does not establish workload
ownership or synchronization success.

Existing workload differences require analysis before adoption.

Manual synchronization requires a separate acceptance decision.

Repository CI must validate Application specifications,
AppProject relationships and resource authorization coverage.

The configured shared-resource protection must be exercised
during an appropriate future synchronization acceptance test.

## Validation Semantics

Completed initialization Job Pods must be evaluated according
to their lifecycle rather than continuous readiness.

Application generation must be interpreted using the installed
CRD semantics.

Identity and exact specification preservation remain mandatory.

## Related Decisions

- [GitOps apply strategy](ADR-001-gitops-apply-strategy.md)
- [Initialization Job lifecycle](ADR-002-initialization-job-lifecycle.md)
- [AppProject security boundaries](ADR-003-appproject-security-boundaries.md)
