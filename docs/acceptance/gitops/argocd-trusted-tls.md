# Argo CD Trusted TLS Acceptance

## 1. Acceptance Summary

| Attribute | Result |
| --- | --- |
| Project | DevOps Order Platform |
| Phase | 15.13.5.8 |
| Environment | Local Kubernetes |
| Acceptance date (UTC) | 2026-12-14 |
| Argo CD version | v3.6.4 |
| Helm chart | argo-cd-10.20.6 |
| Helm revision | 5 |
| Management endpoint | https://localhost:8443 |
| Runtime acceptance | PASS |
| Operational limitations | Documented |

The Argo CD management endpoint was migrated from its original
self-signed certificate to a server certificate issued by a
dedicated local Root Certificate Authority.

Trusted browser access, authenticated CLI access, certificate
identity verification and runtime regression acceptance were
completed successfully.

This acceptance applies to the local Kubernetes environment.
It does not constitute production PKI or high-availability
certification.

## 2. Security Objectives

- Establish a trusted certificate chain for Argo CD.
- Enforce server hostname verification.
- Avoid routine use of insecure TLS verification.
- Protect existing authentication credentials.
- Keep private PKI material outside the Git repository.
- Preserve the existing Helm release and network isolation.
- Preserve application workloads and persistent storage.
- Validate existing application and observability health.
- Establish documented certificate lifecycle procedures.

## 3. Environment

| Component | Configuration |
| --- | --- |
| Kubernetes | v1.36.7 |
| Cluster | devops-order-platform |
| Control-plane nodes | 1 |
| Worker nodes | 2 |
| Container runtime | containerd 2.2.1 |
| CNI | Cilium |
| Argo CD namespace | argocd |
| Argo CD server Service | ClusterIP |
| Administrative access | Loopback-only kubectl port-forward |

The canonical administrative endpoint remains
https://localhost:8443.

No public Argo CD ingress or LoadBalancer endpoint was
introduced during this phase.

## 4. Initial TLS State

The original Argo CD server presented a self-signed certificate.

Default client trust verification rejected that certificate.
The existing server configuration already enabled TLS.

The implementation therefore focused on certificate trust and
identity verification rather than enabling plaintext transport
or redesigning the management endpoint.

## 5. Certificate Trust Architecture

The local Root CA directly signs the Argo CD server certificate.

The Root CA private key is encrypted and retained outside
Kubernetes and Git.

The server private key and certificate are installed in a
dedicated Kubernetes TLS Secret.

The Root CA certificate is trusted by the administrative
browser and the trusted CLI process.

### Certificate Inventory

| Attribute | Root CA | Server certificate |
| --- | --- | --- |
| Algorithm | RSA 4096 | RSA 2048 |
| Signature algorithm | SHA256 with RSA | SHA256 with RSA |
| Issued | 2026-12-13 | 2026-12-13 |
| Expires | 2036-12-10 | 2027-12-13 |
| Validity | 3650 days | 365 days |
| Basic constraints | CA:TRUE, pathlen:0 | CA:FALSE |
| Private key encryption | Encrypted | Unencrypted |
| Local private key mode | 600 | 600 |

The server certificate contains the following DNS identities:

- localhost
- argocd-server
- argocd-server.argocd
- argocd-server.argocd.svc
- argocd-server.argocd.svc.cluster.local

The certificate is not valid for the IP address 127.0.0.1
or arbitrary external DNS names.

The local Root CA is dedicated to this environment and must
not be treated as a public or organization-wide CA.

## 6. Offline Certificate Acceptance

The following checks passed before deployment:

- Root CA private key validation.
- Root CA certificate self-signature verification.
- Server private key validation.
- Certificate signing request signature verification.
- Server key, CSR and certificate public-key consistency.
- Certificate chain verification.
- TLS server authentication purpose.
- Expected DNS SAN inventory.
- Positive hostname verification for all five DNS identities.
- Negative verification for unauthorized DNS identities.
- Negative verification for the loopback IP address.
- Negative verification without the approved CA.
- Certificate validity and local filesystem protection.

Private key contents and passphrases are excluded from this
acceptance document.

## 7. Controlled Certificate Deployment

The dedicated Secret has the following identity:

| Attribute | Value |
| --- | --- |
| Namespace | argocd |
| Name | argocd-server-tls |
| Type | kubernetes.io/tls |
| Required data keys | tls.crt, tls.key |
| Ownership | Separately managed from Helm |

Client-side and server-side dry-run validation preceded
Secret creation.

The deployed certificate and private key were verified
against their approved local source files.

No raw private key material was committed to Git.

## 8. Certificate Activation

The initial live TLS connection continued to present the
original certificate after creation of the dedicated Secret.

Inspection did not establish an RBAC denial or a missing
Helm-managed volume mount as the cause.

A controlled restart of the Argo CD server Deployment
successfully activated the new certificate.

The exact cause of the initial automatic activation failure
was not established.

The restart preflight script encountered a syntax defect.
Subsequent runtime checks validated the resulting state,
but do not retroactively establish successful preflight
execution.

The approved runtime changes were:

- Replacement of one Argo CD server pod.
- Addition of the server Deployment restart annotation.
- Removal of legacy TLS certificate and key fields from
  the existing argocd-secret.

The legacy TLS field removal was accepted after scoped
credential reconciliation. The exact reconciliation actor
was not independently proven.

The remaining five Argo CD pods were preserved during the
detailed regression comparison.

## 9. Live TLS Acceptance

| Attribute | Accepted result |
| --- | --- |
| TLS protocol | TLS 1.3 |
| Cipher suite | TLS_AES_128_GCM_SHA256 |
| Handshake signature | RSA-PSS |
| Ephemeral key exchange | X25519 |
| Certificate chain | Verified |
| Peer hostname | localhost |
| Live certificate identity | Exact approved certificate |
| Untrusted CA negative control | Rejected |
| Incorrect hostname negative control | Rejected |

The observed TLS 1.3 negotiation does not establish that
all older protocol versions are disabled.

## 10. Browser and CLI Trust

### Browser

The local Root CA certificate was imported into the
administrative Firefox certificate trust store.

The operator confirmed successful trusted access using
the canonical localhost endpoint.

The operator also confirmed hostname rejection when using
127.0.0.1 instead of localhost.

Browser acceptance was operator-reported. A separate
pre-import browser rejection record was not captured.

### CLI

The initial CLI login did not establish the intended
certificate trust using the server certificate option alone.

The resulting insecure local CLI configuration was rejected
as an acceptable operational configuration.

A corrected CLI login succeeded using process-specific
Root CA trust through SSL_CERT_FILE.

The trusted CLI wrapper selects the approved CA, endpoint
and dedicated CLI configuration.

Positive authentication checks and selected negative
insecure-option controls passed.

The wrapper is an operational convenience and guardrail,
not an independent security boundary. It depends on the
local executable path and protected configuration files.

The initial unverified login justifies precautionary
administrator password rotation. No credential interception
was established.

## 11. Protected Credential Reconciliation

The protected Secret inventory was compared before and
after certificate activation.

The approved reconciliation preserved:

- Three protected Secret identities and types.
- Thirteen remaining authentication-related data values.
- Existing Redis authentication material.
- Existing Argo CD local account authentication material.

Only the two legacy TLS fields were removed from the
original argocd-secret data inventory.

The dedicated TLS Secret was validated independently.

Raw Secret values and private credential hash inventories
are excluded from the public repository.

## 12. Runtime Regression Acceptance

| Acceptance area | Result |
| --- | --- |
| Kubernetes nodes | 3/3 Ready |
| Argo CD pods | 6/6 Running and Ready |
| Application pods | 8/8 Running and Ready |
| Observability pods | 8/8 Running and Ready |
| Completed Job pods | 2/2 |
| Historical container restarts | 11 |
| Additional container restarts | 0 |
| PersistentVolumeClaims | 7/7 preserved |
| PersistentVolumes | 7/7 preserved |
| Persistent storage | 24Gi |
| Kubernetes NetworkPolicies | 31 |
| CiliumNetworkPolicies | 6 |
| Helm revision | 5 preserved |

Detailed pod regression accepted one intentional Argo CD
server replacement.

Storage regression verified existing PVC and PV identities,
bindings and specifications.

Configuration regression verified the historical Argo CD
policy scope and workload configuration, with the approved
server restart annotation as an exception.

The cluster-wide network policy inventory was also checked.
This does not establish exact historical specification
equality for every application and observability policy.

## 13. Functional Application Acceptance

| Component | Result |
| --- | --- |
| Application Gateway | Operational |
| Backend liveness | HTTP 200 |
| Backend readiness | HTTP 200 |
| Product inventory | 3/3 |
| Product stock quantities | 8, 49, 98 |
| PostgreSQL readiness | PASS |
| Database migration | f50ed61c83ee |
| Existing orders | 3/3 |
| Published outbox events | 3/3 |
| Processed events | 3/3 |
| Event reconciliation | PASS |
| Redis authentication | PASS |
| Redis persistence status | Healthy |
| RabbitMQ broker | Running |
| RabbitMQ resource alarms | None |
| RabbitMQ queue inventory | 3/3 |
| Main queue consumers | 1 |

PostgreSQL business consistency was validated using a
read-only repeatable-read transaction.

All three existing outbox events were published and
reconciled with their processed-event records.

No new business order was required for this checkpoint.

Redis rejected unauthenticated access and accepted
authenticated PING. RDB and AOF runtime status were healthy.

## 14. Observability Acceptance

| Component | Result |
| --- | --- |
| Prometheus readiness | HTTP 200 |
| Prometheus scrape targets | 6/6 healthy |
| Prometheus up metrics | 6/6 equal to 1 |
| Grafana database health | OK |
| Loki readiness | HTTP 200 |
| Tempo readiness | HTTP 200 |
| OpenTelemetry Collector | HTTP 200 |
| Alloy DaemonSet | 3/3 Ready |
| Temporary diagnostic listeners | 4/4 released |

Temporary loopback-only port-forward sessions were used
for administrative diagnostics.

The original Argo CD administrative listener was preserved.

The checks establish component readiness and configured
Prometheus scrape coverage at the observation time.

Fresh end-to-end log ingestion and distributed trace
delivery were not tested during this checkpoint.

## 15. Engineering Findings

| ID | Finding | Disposition |
| --- | --- | --- |
| TLS-001 | Initial automatic certificate activation failed | Resolved operationally by restart; exact cause unconfirmed |
| TLS-002 | Restart preflight syntax defect | Documented; subsequent runtime checks passed |
| TLS-003 | Legacy TLS fields removed | Accepted scoped reconciliation |
| TLS-004 | GHCR webhook secret not configured | Deferred |
| TLS-005 | Docker Hub webhook disabled | Deferred |
| TLS-006 | Initial CLI trust failure | Resolved using process-specific CA trust |
| TLS-007 | Insecure CLI configuration persisted | Corrected |
| TLS-008 | External CLI CA trust required | Managed through trusted wrapper |
| TLS-009 | Configuration comparison scope mismatch | Closed |
| TLS-010 | Redis authentication omitted from validation | Closed |
| TLS-011 | Evidence permission discrepancy | Closed |
| TLS-012 | Redis discovery Python syntax defect | Closed |
| TLS-013 | Nested Markdown fences disrupted runbook creation | Closed after corrected heredoc and structural validation |

Original unsuccessful validation evidence was preserved
where captured.

The corrected validation results do not erase the original
engineering findings.

## 16. Evidence Management

| Evidence category | Files |
| --- | --- |
| Historical runtime regression evidence | 75 |
| Final acceptance evidence | 7 |
| Total runtime regression evidence | 82 |
| Functional regression evidence subset | 36 |

Historical runtime regression checksums were verified
successfully for all 75 files.

Evidence directories use mode 700. Evidence files use
mode 600, with mode 700 permitted for validation scripts.

The checksum manifest is unsigned and does not establish
immutable audit retention. The seven final acceptance
files are outside that historical checksum manifest.

Raw evidence is retained separately from the public Git
repository.

Persistent local evidence retention was completed on
2026-12-14 UTC.

| Retention acceptance | Result |
| --- | --- |
| Original TLS evidence files | 141 |
| Runtime regression evidence subset | 82 |
| Retention metadata files | 3 |
| Total retained files | 144 |
| Source and destination checksum verification | 141/141 |
| Preserved evidence directories | 11 |
| Original temporary evidence | Preserved |
| Ownership and permissions | Preserved |
| Repository boundary | Outside Git |

The retained evidence is stored under a dedicated
audit-evidence hierarchy outside the repository.

A relative-path SHA-256 manifest supports independent
verification of the complete retained evidence inventory.

The original empty HTTPS response file was preserved as
a historical negative-control exception. Its companion
error report and exit code confirmed certificate
verification failure.

A targeted sensitive material preflight reported no
findings. This was not a comprehensive secret scan.

Persistent local retention does not establish encrypted
backup, immutable storage or disaster recovery readiness.

Filesystem encryption remains unverified. Encrypted
off-host backup and restoration testing remain pending.

## 17. Known Limitations and Follow-up

- Administrator password rotation remains a recommended
  precaution pending authorization.
- Server-side invalidation of the initial failed-trust
  CLI session was not independently established.
- Encrypted off-host PKI backup remains pending.
- Certificate renewal has not been rehearsed.
- Certificate disaster recovery has not been tested.
- Kubernetes Secret encryption at rest was not verified.
- Certificate expiration monitoring is not implemented.
- Continuous service availability was not established.
- Storage preservation does not constitute backup and
  restore acceptance.
- Application business consistency checks do not establish
  byte-for-byte historical database equality.
- Redis memory limits and cache effectiveness require
  future workload evaluation.
- Production endpoint, managed PKI and high-availability
  architecture remain outside this local acceptance scope.

## 18. Final Acceptance

The local Argo CD trusted TLS implementation is accepted.

The approved certificate is operational, trusted client
access is established, the Helm release remains unchanged
and no unresolved runtime regression failure was detected.

Operational certificate lifecycle procedures are maintained
in the separate
[Argo CD Certificate Lifecycle Runbook](../../runbooks/gitops/argocd-certificate-lifecycle.md).

Documentation and Git publication are separate completion
gates for this phase.
