# Argo CD Applications

This directory contains declarative Argo CD Application definitions
for the DevOps Order Platform.

## Local Applications

| Application | AppProject | Source overlay | Resources |
|---|---|---|---:|
| platform-bootstrap-local | platform-bootstrap | k8s/overlays/local/bootstrap | 2 |
| order-platform-local | order-platform | k8s/overlays/local/order-platform | 43 |
| observability-local | observability | k8s/overlays/local/observability | 46 |

The Applications track the main branch of the approved repository.

## Directory Structure

    gitops/applications/
    ├── README.md
    └── local/
        ├── kustomization.yaml
        ├── platform-bootstrap.yaml
        ├── order-platform.yaml
        └── observability.yaml

## Configuration Validation

Render the Application definitions:

    kubectl kustomize gitops/applications/local

Validate Kubernetes and Argo CD configuration:

    python3 k8s/scripts/validate-overlays.py

Execute the Argo CD security tests:

    python3 -m unittest discover -s k8s/scripts -p 'test_validate_argocd.py' -v

## Synchronization Safety

All Applications use manual synchronization.

The FailOnSharedResource=true synchronization option is configured
to protect against synchronization of resources already tracked by
another Argo CD Application.

Automated synchronization, automated pruning, self-healing, Force
and Replace options are not configured.

Cascading deletion finalizers are intentionally absent.

## Registration and Adoption

Application registration establishes persistent desired-state
comparison without requesting workload synchronization.

Existing workloads must undergo adoption analysis before the
first manual synchronization.

Healthy and OutOfSync is an accepted transitional state during
this architecture phase.

Do not enable automated synchronization or execute a manual sync
until the adoption acceptance requirements have been satisfied.

## Related Documentation

- [AppProject configuration](../projects/README.md)
- [Application architecture](../../docs/architecture/application-architecture.md)
- [Acceptance report](../../docs/acceptance/gitops/argocd-application-architecture.md)
- [Registration and adoption decision](../../docs/decisions/ADR-004-application-registration-and-adoption.md)

## Adoption Preparation

All 91 existing desired resources have passed tracking-aware
client-side apply prediction.

The Applications remain manually synchronized.

Initial synchronization must follow the controlled adoption plan
and independent acceptance gates.

- [Workload adoption acceptance](../../docs/acceptance/gitops/argocd-workload-adoption.md)
- [ADR-005: Controlled workload adoption](../../docs/decisions/ADR-005-controlled-workload-adoption.md)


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

See the [initial manual synchronization acceptance](../../docs/acceptance/gitops/argocd-initial-manual-synchronization.md)
for the actual execution results, preservation checks and
operational limitations.
