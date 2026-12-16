# Argo CD AppProject Security Acceptance

## 1. Acceptance Scope

Phase: 15.13.6

Environment: Local Kubernetes platform

| Component | Version |
|---|---|
| Kubernetes | v1.36.7 |
| Argo CD | v3.6.4 |
| Argo CD Helm chart | 10.20.6 |
| Helm release revision | 5 |

Argo CD upstream source revision:

79451a971995f2e3d61cb6dd222755f78c172afd

Application acceptance source revision:

801855158f3003ae6ff1fca5cc84f2902ba6ed9b

The objective was to establish AppProject authorization boundaries
without synchronizing, replacing, or adopting existing workloads.

## 2. Configuration Acceptance

| Acceptance Criterion | Result |
|---|---|
| Rendered Kubernetes resource inventory | 91/91 |
| AppProject server-side validation | 4/4 |
| Dedicated AppProject deployment | 3/3 |
| Restricted default AppProject | Accepted |
| Live AppProject configuration | 4/4 |
| Existing Argo CD RBAC | Preserved |

The dedicated projects were created before restricting the
default project.

## 3. Positive Application Acceptance

| Project | Compared Resources |
|---|---:|
| platform-bootstrap | 2 |
| order-platform | 43 |
| observability | 46 |
| Total | 91 |

Three temporary Applications completed comparison using the
approved repository, source revision, and destinations.

All expected resource identities were observed.

No synchronization operation was requested.

This demonstrates positive comparison acceptance, not successful
deployment or synchronization authorization.

## 4. Source and Destination Authorization

| Test | Boundary | Result |
|---|---|---|
| AP-N01 | Restricted default project | Explicit repository and destination rejection |
| AP-N02 | Unauthorized repository | Explicit repository rejection |
| AP-N03 | Unauthorized destination cluster | Inconclusive |
| AP-N04 | Unauthorized destination namespace | Explicit destination rejection |

Three of four test cases demonstrated explicit AppProject policy
rejection.

AP-N03 encountered an unregistered-cluster error before isolated
AppProject cluster authorization could be established.

No artificial cluster registration or credentials were introduced.

## 5. Resource Authorization

The upstream source revision matching the installed Argo CD
version was inspected to establish resource matching behavior.

Two temporary Applications compared the order-platform overlay
under different AppProject authorization boundaries.

| Project | Compared | Restricted | Permitted Comparison |
|---|---:|---:|---:|
| platform-bootstrap | 43 | 43 | 0 |
| observability | 43 | 7 | 36 |
| Total | 86 | 50 | 36 |

All 86 expected comparison observations were accepted.

The trusted Argo CD API agreed with all 86 resource statuses.

Restricted resources appeared with Unknown synchronization
status during these tests.

Permitted comparison does not establish permission to complete
an actual synchronization operation.

The upstream source was inspected but not independently built
or tested. Source revision matching does not establish container
image provenance.

## 6. Security Test Register

| Test | Boundary | Classification |
|---|---|---|
| AP-N01 | Restricted default project | Runtime policy rejection |
| AP-N02 | Unauthorized repository | Runtime policy rejection |
| AP-N03 | Unauthorized cluster | Inconclusive; deferred |
| AP-N04 | Unauthorized namespace | Runtime policy rejection |
| AP-N05 | Unauthorized Namespace name | Source-level verification |
| AP-N06 | Unauthorized ClusterRole | Source-level verification |
| AP-N07 | Unauthorized Secret | Source-level verification |
| AP-N08 | Unauthorized StatefulSet | Runtime comparison restriction |
| AP-N09 | Unauthorized ConfigMap | Runtime comparison restriction |
| AP-B01 | Cross-namespace Deployment authority | Known boundary confirmed |

Dedicated runtime fixtures were not executed for AP-N05 through
AP-N07.

End-to-end synchronization rejection remains outside the
accepted test scope.

## 7. Controlled Application Cleanup

Nine temporary Applications were created and subsequently removed:

- Three positive comparison Applications.
- Four source and destination negative test Applications.
- Two resource authorization comparison Applications.

Cleanup used orphan propagation and Kubernetes API deletion
preconditions based on UID and resourceVersion.

After a concurrency conflict, the procedure was improved to
perform a fresh read, validation, and immediate protected deletion.

No force deletion, workload restart, or synchronization operation
was required.

Final Application inventory: zero.

Final ApplicationSet inventory: zero.

## 8. Final Platform Runtime Regression

| Acceptance Criterion | Result |
|---|---|
| Kubernetes nodes Ready | 3/3 |
| AppProject identity and specification | 4/4 preserved |
| Argo CD RBAC | Preserved |
| Argo CD pod runtime identities | 6/6 |
| Order platform pod runtime identities | 10/10 |
| Observability pod runtime identities | 8/8 |
| Total pod runtime identities | 24/24 |
| PersistentVolumeClaims Bound | 7/7 |
| PersistentVolumes Bound | 7/7 |
| PersistentVolume Retain policy | 7/7 |
| Kubernetes NetworkPolicies | 31/31 preserved |
| CiliumNetworkPolicies | 6/6 preserved |
| Argo CD Helm release | Revision 5 preserved |

Runtime comparisons included pod UIDs, container IDs, image IDs,
restart counts, readiness, and network addresses.

Persistent storage identity and specification were preserved.

## 9. Business Service Acceptance

| Verification | Result |
|---|---|
| Backend liveness | Healthy |
| Backend readiness | Healthy |
| Product catalog | 3/3 preserved |
| Grafana database health | Healthy |
| Grafana version and commit | Preserved |
| Trusted Argo CD administrator authentication | Successful |

Business verification used read-only requests.

No additional orders were created during final regression.

## 10. Observability Acceptance

| Component | Result |
|---|---|
| Prometheus readiness | HTTP 200 |
| Loki readiness | HTTP 200 |
| Tempo readiness | HTTP 200 |
| OpenTelemetry Collector readiness | HTTP 200 |
| Prometheus active scrape targets | 6/6 UP |
| Prometheus up series agreement | 6/6 |
| Active scrape errors | 0 |
| Alloy DaemonSet readiness | 3/3 |

Temporary loopback-only port-forward sessions were terminated
after verification.

## 11. Incident and Recovery Register

| ID | Observation | Disposition |
|---|---|---|
| APPPROJECT-001 | Expired Argo CD CLI authentication | Closed; trusted authentication restored |
| APPPROJECT-002 | BrokenPipeError during default restriction validation | Closed; independent read-only recovery accepted |
| APPPROJECT-003 | Authorization matcher missed repository rejection wording | Closed; corrected classification |
| APPPROJECT-004 | Authorization matcher missed destination rejection wording | Closed; corrected classification |
| APPPROJECT-005 | Unregistered cluster prevented isolated authorization test | Deferred; AP-N03 inconclusive |
| APPPROJECT-006 | Incomplete negative Application cleanup and evidence sequencing | Closed; protected recovery accepted |
| APPPROJECT-007 | Kubernetes API resourceVersion concurrency conflict | Closed; fresh-read protected deletion accepted |
| APPPROJECT-008 | Acceptance document absent despite creation success message | Closed; document restored and publication inventory accepted |
| APPPROJECT-009 | Architecture document contained shell instructions and acceptance report content | Closed; architecture restored and documentation revalidation accepted |

Original unsuccessful evidence was preserved.

The exact underlying causes of the BrokenPipeError, original
incomplete cleanup, and missing documentation were not established.

Git ignore exclusion was ruled out for APPPROJECT-008.

Documentation inspection confirmed that the architecture document
contained unintended shell instructions and acceptance report
content.

The original documentation command used nested Markdown code
fences, which introduced a formatting and copy-execution risk.

The exact execution sequence was not reconstructed.

The original contaminated document and unsuccessful validation
reports were preserved outside the repository.

Recovery restored the intended architecture document, verified
all seven documentation identities and local links, confirmed
the exact twelve-file publication scope, and established that
the AppProject manifest render remained unchanged.


## 12. Additional Operational Observations

The OpenTelemetry Collector returned a successful readiness
response, but its reported startup timestamp and uptime appeared
inconsistent with the observation date.

The cause was not established.

No operational impact was demonstrated by the regression.
Timekeeping investigation was deferred.

A transient connection refusal during temporary Kubernetes API
proxy startup did not prevent successful protected deletion.

## 13. Evidence Integrity

| Evidence Package | Verified Files |
|---|---:|
| Source and destination authorization | 109/109 |
| Resource authorization | 92/92 |
| Final runtime regression | 41/41 |
| Subtotal | 242/242 |

The subtotal excludes other phase evidence packages.

Evidence directories use mode 700 and evidence files use mode 600.

Historical empty reports from unsuccessful cleanup and documentation
validation attempts are retained as evidence exceptions.

Raw operational evidence is excluded from the public repository.

Local SHA-256 manifests establish evidence consistency but do not
establish immutability, independent timestamping, or off-host backup.

## 14. Acceptance Limitations

- AP-N03 remains inconclusive.
- AP-N05 through AP-N07 lack dedicated runtime fixture execution.
- End-to-end synchronization authorization was not tested.
- Observability retains cross-namespace resource-kind authority.
- Namespaced resource names are not individually restricted.
- AppProject repository permissions do not restrict source paths.
- Direct Secret restrictions do not prevent indirect Secret use.
- Port-forward checks do not establish Pod-to-Pod policy enforcement.
- Readiness does not establish fresh end-to-end log or trace delivery.
- Successful metric scraping does not prove every metric is correct.
- Runtime snapshots do not establish continuous availability.
- Storage identity does not establish complete database integrity.
- Local checksums do not provide immutable evidence storage.

## 15. Acceptance Conclusion

The AppProject security implementation is operationally accepted
within the documented configuration, comparison, authorization,
cleanup, and runtime regression scope.

Persistent GitOps Application deployment and workload adoption
are subsequent implementation phases.

## 16. Related Documentation

- [AppProject security architecture](../../architecture/appproject-security.md)
- [Architecture decision](../../decisions/ADR-003-appproject-security-boundaries.md)
- [AppProject configuration](../../../gitops/projects/README.md)
