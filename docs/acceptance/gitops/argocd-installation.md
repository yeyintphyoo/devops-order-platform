# Argo CD Installation Acceptance

> Historical acceptance record for the initial Helm revision 1
> installation. Security findings below describe the environment
> at that installation checkpoint, not the current revision 5
> configuration. See the subsequent acceptance section.


## Installation Summary

- Phase: 15.13.4
- Date: 2026-12-10
- Environment: local Kubernetes infrastructure
- Kubernetes context: kubernetes-admin@devops-order-platform
- Helm release: argocd
- Namespace: argocd
- Helm chart: 10.20.6
- Argo CD version: v3.6.4
- Helm revision: 1
- Helm status: deployed

## Acceptance Results

| Test | Description | Result |
|---|---|---|
| ARGO-INST-001 | Infrastructure readiness | PASS |
| ARGO-INST-002 | Version and chart provenance | PASS |
| ARGO-INST-003 | Helm values configuration | PASS |
| ARGO-INST-004 | Pre-installation validation | PASS with limitations |
| ARGO-INST-005 | Helm installation | PASS |
| ARGO-INST-006A | Permanent workload readiness | PASS 6/6 |
| ARGO-INST-006B | Workload rollouts | PASS 6/6 |
| ARGO-INST-006C | CRD establishment | PASS 3/3 |
| ARGO-INST-006D | Runtime Secret initialization | PASS 3/3 |
| ARGO-INST-006E | No registered Applications or ApplicationSets | PASS |
| ARGO-INST-006F | NetworkPolicy review | PASS with findings |
| ARGO-INST-006G | Resource allocation | PASS |
| ARGO-INST-007A | Runtime version verification | PASS |
| ARGO-INST-007B | Kustomize version identification | PASS |
| ARGO-INST-007C | Kustomize semantic compatibility | PASS 91/91 |
| ARGO-INST-007D | Host CLI installation and integrity | PASS |
| ARGO-INST-008A | Existing resource preservation | PASS 31/31 |
| ARGO-INST-008B | Existing Pod preservation | PASS 18/18 |
| ARGO-INST-008C | Persistent storage preservation | PASS |
| ARGO-INST-008D | Business inventory preservation | PASS |

## Chart Verification

Chart SHA-256:

0dca68ac8ccf565d40c56cff2b9e6a2a6495f6ade3754baa4f94e5cf7cfa33ad

Signing key fingerprint:

2B8F 22F5 7260 EFA6 7BE1 C582 4B11 F800 CD9D 2252

The Helm provenance signature and package checksum passed.

Independent confirmation of the publisher signing key
fingerprint was not established in the recorded evidence.

Pre-installation validation did not include a Kubernetes
server-side admission dry-run. This remains a limitation
of the initial installation acceptance.

## Rendered Configuration

The reviewed chart rendered 52 Kubernetes resources.

All six permanent workloads matched the intended replica
counts and resource allocations.

An unsupported applicationSet.enabled parameter was removed.

Semantic comparison confirmed that all 52 rendered resources
remained unchanged after removing the unused parameter.

## Runtime Acceptance

- Five Deployments ready.
- One StatefulSet ready.
- Six permanent Pods running.
- Zero container restarts at the acceptance checkpoint.
- Three Argo CD CRDs established.
- Required administrator and Redis Secrets initialized.
- Zero registered Applications.
- Zero registered ApplicationSets.
- Default AppProject present.

## Resource Allocation

Observed worker allocation increases matched the intended
Argo CD resource configuration exactly.

| Resource | Expected increase | Actual increase |
|---|---|---|
| CPU requests | 800m | 800m |
| Memory requests | 1216Mi | 1216Mi |
| CPU limits | 3500m | 3500m |
| Memory limits | 3328Mi | 3328Mi |

Initial idle utilization:

- CPU: 13m
- Memory: 116Mi

These measurements are not representative of active
application reconciliation or production load.

## Kustomize Compatibility

Published Git baseline:

55d30c2d2c019ca0ff8530a528ea838b79bd8393

Local and CI Kustomize version: v5.8.1

Argo CD bundled Kustomize version: v5.8.3

| Overlay | Resources | Semantic equivalence |
|---|---|---|
| bootstrap | 2 | PASS |
| order-platform | 43 | PASS |
| observability | 46 | PASS |
| Total | 91 | PASS |

No missing, unexpected or changed resources were detected.

The existing Kustomize versions are retained for this baseline.

The comparison exercised the bundled Kustomize binary directly.
Full Argo CD repository-server manifest generation remains
subject to validation during Application registration.

## CLI Verification

Argo CD CLI version: v3.6.4

Platform: linux/amd64

Source commit:

79451a971995f2e3d61cb6dd222755f78c172afd

CLI SHA-256:

918edd91b3e2d5444fc0c682336707cf3fd9eca73bb80a95b890a46494ebef7c

The downloaded binary matched the SHA-256 digest published
in the GitHub release asset metadata.

This was release asset integrity verification, not independent
publisher signature verification.

## Existing Platform Preservation

Pre-installation and post-installation comparisons verified:

- 31 resource identities and specifications unchanged.
- 18 Pod identities and container restart counts unchanged.
- Nine existing Deployments ready.
- Three existing StatefulSets ready.
- Alloy DaemonSet ready on all three nodes.
- Two initialization Jobs remained completed.
- Seven PersistentVolumeClaims remained Bound.
- Seven PersistentVolumes remained Bound with Retain policy.

Business inventory:

| Product | Before | After |
|---|---|---|
| Laptop | 8 | 8 |
| Keyboard | 49 | 49 |
| Mouse | 98 | 98 |

Application liveness, application readiness and Grafana
database health checks passed.

No changes were detected within the tested preservation scope.

Continuous availability throughout installation was not measured,
so this acceptance does not independently prove zero downtime.

## Security Findings and Limitations

- Broad chart-default Kubernetes RBAC retained for the local lab.
- Five built-in NetworkPolicies provide partial ingress isolation.
- API server ingress is unrestricted by the built-in policies.
- No egress isolation is configured by these policies.
- ApplicationSet is not selected by the five installed policies.
- Metrics ingress is permitted from all namespaces on selected Pods.
- Initial administrator credential rotation remains pending.
- Individual container image authenticity was not independently verified.
- Container images are version-tagged rather than digest-pinned.
- Non-HA architecture is intentional for the local environment.
- Continuous availability and disaster recovery were not tested.

## Acceptance Conclusion

The Argo CD installation is technically accepted for the
dedicated local learning environment, with documented
security and availability limitations.

The existing application and observability platforms were
preserved within the tested scope.

The next phase is administrative access and security.
Application adoption and synchronization remain deferred.


## Subsequent Security Acceptance

Updated: 2026-12-13

The initial installation was followed by administrative
access, local RBAC and network security engineering.

The currently accepted Helm revision is 5.

| Security area | Subsequent status |
|---|---|
| Initial administrator credential rotation | Completed |
| Initial administrator Secret removal | Completed |
| Canonical local server URL | Configured |
| Local accounts and RBAC | Implemented and tested |
| Anonymous access | Disabled |
| Interactive container execution | Disabled |
| Default-deny ingress and egress | Implemented |
| Helm-generated NetworkPolicies | Removed |
| Custom Kubernetes NetworkPolicies | 6 |
| Custom CiliumNetworkPolicies | 2 |
| Network connectivity acceptance | 71/71 PASS |
| Declarative network policy acceptance | 8/8 PASS |
| Helm rendered resource acceptance | 47/47 PASS |
| Trusted TLS | Pending |
| Default AppProject restrictions | Pending |
| Application adoption | Pending |

The local RBAC configuration was tested within the
available authorization scope.

Application visibility and functional authorization
against registered Applications remain subject to
subsequent validation.

The original installation findings remain preserved
above as historical evidence.

See [Argo CD Network Security Acceptance](argocd-network-security.md) for the subsequent network
security implementation and acceptance results.
