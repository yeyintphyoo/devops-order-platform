# Argo CD Network Security Acceptance

## 1. Acceptance Summary

- Phase: 15.13.5.7
- Acceptance date: 2026-12-13
- Environment: dedicated local Kubernetes infrastructure
- Kubernetes context: kubernetes-admin@devops-order-platform
- Namespace: argocd
- Helm release: argocd
- Helm revision: 5
- Helm status: deployed
- Result: PASS within documented scope

The Argo CD control plane has been migrated from partial
Helm-generated ingress isolation to explicit custom
ingress and egress network security policies.

## 2. Environment

| Component | Version |
|---|---|
| Kubernetes | v1.36.7 |
| Cilium | v1.20.5 |
| Helm | v3.18.4 |
| Argo CD Helm chart | 10.20.6 |
| Argo CD | v3.6.4 |

The environment consists of one control-plane node and
two worker nodes.

Argo CD operates in a standard non-HA configuration.

## 3. Initial Security Findings

| Finding | Initial condition | Resolution |
|---|---|---|
| ARGO-SEC-001 | Server ingress unrestricted by chart policy | Explicit ingress isolation |
| ARGO-SEC-002 | No dedicated egress isolation | Default-deny and explicit egress authorization |
| ARGO-SEC-003 | Broad metrics ingress permissions | Removed broad chart-generated allowances |
| ARGO-SEC-004 | ApplicationSet not isolated by chart policies | Namespace-wide isolation |

These findings are remediated within the tested
network policy scope.

Node-originated traffic, host networking and application
authorization remain separate security considerations.

## 4. Declarative Security Design

The final configuration consists of:

- One namespace-wide default-deny NetworkPolicy.
- One DNS authorization NetworkPolicy.
- Two Redis connectivity NetworkPolicies.
- Two repository-server connectivity NetworkPolicies.
- One Kubernetes API CiliumNetworkPolicy.
- One external Git access CiliumNetworkPolicy.

All nine Helm networkPolicy.create settings are disabled.

The network security configuration is maintained separately
from Helm-managed control plane resources.

See the network policy architecture:

[Network Security Configuration](../../../gitops/bootstrap/argocd/network-policies/README.md)

## 5. Controlled Deployment

| Helm revision | Operation | Description |
|---|---|---|
| 1 | Install | Initial Argo CD installation |
| 2 | Upgrade | Canonical local server URL |
| 3 | Upgrade | Local accounts and RBAC |
| 4 | Rollback | Recovery reference executed during preparation |
| 5 | Upgrade | Disable chart-generated NetworkPolicies |

Revision 4 was verified against the revision 3 baseline
before the network security migration continued.

The migration introduced the custom policies while a
temporary egress allowance protected required connectivity.

The temporary allowance was subsequently removed and
restricted connectivity was verified.

Helm revision 5 removed exactly five chart-generated
NetworkPolicies.

The final deployment contains six Kubernetes NetworkPolicies
and two valid CiliumNetworkPolicies.

No temporary diagnostic or transition policies remain.

## 6. Connectivity Acceptance

### Authorized Connectivity

| Test category | Passed |
|---|---:|
| Internal component TCP connectivity | 14/14 |
| Internal DNS resolution | 15/15 |
| Kubernetes API TCP connectivity | 8/8 |
| External GitHub DNS resolution | 1/1 |
| External Git repository access | 1/1 |
| Total | 39/39 |

### Unauthorized Connectivity

| Test category | Denied as expected |
|---|---:|
| Unauthorized Kubernetes API access | 4/4 |
| Unauthorized external connectivity | 7/7 |
| Unauthorized internal connectivity | 6/6 |
| Cross-namespace egress isolation | 8/8 |
| Independent ingress isolation | 7/7 |
| Total | 32/32 |

Total connectivity acceptance: 71/71 PASS.

Negative tests included explicit Cilium policy-denied
verdicts captured through Hubble.

Independent ingress tests used a temporary diagnostic Pod
outside the argocd namespace to distinguish destination
ingress enforcement from source egress enforcement.

Repeated positive controls were not counted again in
the total connectivity score.

TCP connectivity tests establish transport reachability,
not application authentication or authorization.

DNS resolution tests do not independently establish
coverage of both DNS transport protocols.

## 7. Runtime Preservation

| Acceptance category | Result |
|---|---:|
| Pod preservation | 24/24 |
| PersistentVolumeClaim preservation | 7/7 |
| PersistentVolume preservation | 7/7 |
| Total resource preservation | 38/38 |
| Storage protection | 7/7 |
| Protected Secrets | 2/2 |
| Protected Secret data keys | 15/15 |
| Diagnostic cleanup | 12/12 |

The runtime comparison verified Pod identities,
node assignments, Pod IPs, container identities and
restart counts within the accepted baseline.

No additional container restarts were detected during
the tested network security migration and acceptance scope.

Seven PersistentVolumeClaims and seven PersistentVolumes
remained Bound.

All seven protected PersistentVolumes retained their
Retain reclaim policy.

Protected Argo CD and Redis Secret identities and data
hashes remained unchanged across the compared snapshots.

Raw Secret contents and credential hashes are excluded
from this repository.

## 8. Application Health

The following checks passed at the acceptance checkpoints:

- Argo CD API health.
- Order Platform application liveness.
- Order Platform application readiness.
- Product inventory preservation.
- Grafana database health.
- Repository server GitHub repository access.

Product inventory remained:

| Product | Quantity |
|---|---:|
| Laptop | 8 |
| Keyboard | 49 |
| Mouse | 98 |

These checks establish health at the tested checkpoints.
Continuous availability throughout the migration was
not independently measured.

## 9. Cilium Dataplane Acceptance

| Acceptance category | Result |
|---|---:|
| Kubernetes nodes ready | 3/3 |
| Cilium agents healthy | 3/3 |
| Cilium controllers healthy | 184/184 |
| Argo CD endpoint ingress enforcement | 6/6 |
| Argo CD endpoint egress enforcement | 6/6 |
| CiliumNetworkPolicy validity | 2/2 |
| CiliumClusterwideNetworkPolicies | 0 |

Hubble evidence confirmed permitted and denied traffic
for the tested communication paths.

GitHub DNS resolution and subsequent HTTPS connectivity
were verified through Cilium DNS and flow evidence.

The Cilium controller count is a point-in-time health
measurement rather than a permanent configuration target.

## 10. Declarative Acceptance

### Helm Values

The local values file, approved candidate and deployed
revision 5 values are semantically identical.

| Verification | Result |
|---|---|
| NetworkPolicy creation flags | 9/9 disabled |
| Unexpected semantic differences | 0 |
| Helm lint | PASS |
| Helm rendering | PASS |

### Custom Network Policies

| Verification | Result |
|---|---:|
| Repository versus approved deployment artifact | 8/8 |
| Desired policy inventory | 8/8 |
| Live policy inventory | 8/8 |
| Exact policy specification matches | 7/8 |
| Verified API representation equivalence | 1/8 |
| Total semantic matches | 8/8 |
| Unresolved specification differences | 0 |

Kubernetes API serialization omits the empty ingress and
egress lists from the default-deny NetworkPolicy.

Both policyTypes remain explicitly configured.

Server-side dry-run reproduced the live representation,
confirming equivalent ingress and egress isolation semantics.

The repository retains the explicit empty lists for clarity.

No broad resource comparison exclusions were introduced.

### Helm Manifest Preservation

| Verification | Result |
|---|---:|
| Original rendered resources | 52 |
| Final rendered resources | 47 |
| Expected policy removals | 5/5 |
| Unexpected resource additions | 0 |
| Unexpected remaining resource changes | 0 |
| Approved candidate versus final render | 47/47 |
| Final ordinary resources versus stored release | 43/43 |
| Final hook resources versus stored hooks | 4/4 |
| Previous versus current remaining ordinary resources | 43/43 |
| Previous versus current stored hooks | 4/4 |
| Helm-owned network security policies | 0 |

The four Redis Secret initialization hook resources are:

- ServiceAccount.
- Role.
- RoleBinding.
- Job.

The final Helm release comparison passed all five
acceptance categories.

Stored release manifest equality does not independently
establish live equality for every Helm-managed resource.

## 11. Engineering Findings

The following procedural and validation issues were resolved:

| Finding | Resolution |
|---|---|
| Recovery commands executed during preparation | Revision 4 baseline verified before proceeding |
| Diagnostic Pod deletion used incompatible arguments | Separate identity verification and named deletion |
| Endpoint extraction omitted matching records | Exact Pod IP matching |
| Local health check used inactive forwarding port | Verified active localhost forwarding endpoint |
| Values comparison flagged the new commitServer section | Exact expected configuration comparison |
| Default-deny empty lists omitted by Kubernetes API | Server-side dry-run and narrow semantic comparison |
| Initial hook inventory underestimated | Verified all four stored hook resources |

Recovery procedures should be separated from normal
execution instructions to avoid accidental execution.

The successful Helm upgrade provides functional evidence
for the initialization hook, but individual hook logs and
effective permissions were not independently accepted.

## 12. Evidence Management

Raw evidence is retained in a private local audit workspace.

Evidence includes:

- Deployment baselines and Helm release snapshots.
- Positive and negative connectivity test results.
- Hubble flow observations.
- Runtime resource preservation comparisons.
- Storage and credential preservation results.
- Endpoint enforcement and Cilium health snapshots.
- Declarative policy and Helm manifest comparisons.

At documentation review, the network security evidence
occupied approximately 23 MB.

The reviewed evidence directories had permissions 700.
No regular evidence files were accessible by group or
other users.

Raw evidence is not included in the public repository.

Temporary audit storage is not a durable backup.
Long-term evidence retention requires a separate
protected storage procedure.

## 13. Known Limitations

- IPv6 network isolation was not independently tested.
- Repo Server wildcard DNS queries remain permitted.
- FQDN policy does not independently authorize Git paths
  or enforce TLS SNI.
- Trusted Argo CD TLS certificate configuration is pending.
- Default AppProject restrictions are pending.
- Actual Argo CD manifest generation and synchronization
  remain pending.
- Observability namespace cross-isolation was not
  independently tested during this phase.
- Host-network and node-originated traffic require
  separate security assessment.
- Broad chart-default Kubernetes RBAC remains a lab
  limitation.
- Secret encryption at rest was not verified.
- Container images remain version-tagged.
- Continuous availability was not measured.
- Dedicated Argo CD backup and recovery acceptance
  remains pending.
- The control plane is non-HA.

## 14. Final Acceptance

Argo CD network security is technically accepted for the
dedicated local Kubernetes environment within the
documented test scope.

The final acceptance establishes:

- Explicit network policy isolation.
- Verified required connectivity.
- Verified denial of tested unauthorized connectivity.
- Runtime resource and credential preservation.
- Declarative policy consistency.
- Helm release configuration consistency.
- Separate network policy ownership.

Connectivity acceptance: 71/71 PASS.

Declarative policy acceptance: 8/8 PASS.

Helm rendered release acceptance: 47/47 PASS.

Unresolved configuration differences: 0.

Acceptance categories overlap and must not be combined
into an artificial aggregate test count.

Git publication remains subject to staged-content
security scanning and repository review.

Subsequent work includes trusted TLS, AppProject
authorization, Application registration and controlled
workload adoption.
