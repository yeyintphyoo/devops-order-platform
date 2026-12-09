# ADR-001: Initial GitOps Apply Strategy

- Date: 2026-12-09
- Status: Accepted
- Scope: Initial Argo CD adoption of the existing local platform

## Context

The Kubernetes platform was originally deployed using
kubectl client-side apply.

During GitOps preparation, the complete Kustomize overlays
were validated using server-side apply with server dry-run.

The bootstrap overlay passed.

The application and observability overlays encountered
field ownership conflicts with kubectl-client-side-apply.

## Observed Conflicts

Nine conflicting field paths were reported across the
following resource categories:

- StatefulSet volumeClaimTemplates: three.
- Downward API fieldRef: two.
- HTTPRoute parentRefs: two.
- HTTPRoute rules: two.

The conflicts were reported by the Kubernetes API server.

The exact underlying field-value differences were not
investigated individually.

## Options Considered

1. Force server-side apply ownership transfer.
2. Modify manifests to resolve server-side apply conflicts.
3. Retain client-side apply during initial GitOps adoption.

## Decision

Use client-side apply for initial Argo CD adoption.

Do not enable forced ownership transfer, resource replacement
or forced synchronization.

## Validation Evidence

Client-side apply with server dry-run passed for all three overlays.

- Resource identities: 91/91.
- Preserved resource definitions: 91/91.
- Critical specifications preserved: 10/10.
- Unexpected semantic differences: 0.
- Live workload and storage preservation: 47/47.

The existing initialization Jobs and persistent storage
remained unchanged.

No service disruption was detected.

## Consequences

Initial adoption avoids an unnecessary field ownership migration.

Server-side apply conflicts remain a documented limitation.

Actual Argo CD synchronization must still be validated.

A future server-side apply migration requires a separate,
controlled assessment of field ownership and API defaulting.
