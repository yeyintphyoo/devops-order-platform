# Argo CD Certificate Lifecycle Runbook

## 1. Purpose

This runbook defines operational procedures for inspecting,
maintaining, renewing and recovering the local Argo CD
trusted TLS configuration.

The initial implementation and runtime acceptance are
documented in the
[Trusted TLS Acceptance](../../acceptance/gitops/argocd-trusted-tls.md).

Renewal and disaster recovery procedures are proposed
operational procedures and have not yet been rehearsed.

## 2. Operational Baseline

| Attribute | Configuration |
| --- | --- |
| Kubernetes context | kubernetes-admin@devops-order-platform |
| Namespace | argocd |
| Server Deployment | argocd-server |
| Server Service | argocd-server |
| Dedicated TLS Secret | argocd-server-tls |
| Management endpoint | https://localhost:8443 |
| Local listener | 127.0.0.1:8443 |
| Server certificate expiration | 2027-12-13 |
| Root CA expiration | 2036-12-10 |

The server remains configured for TLS transport.

The dedicated TLS Secret is managed separately from Helm.

## 3. Private PKI Management

The local PKI is stored outside the repository.

Example operator environment:

```bash
export ARGOCD_PKI_DIR="$HOME/devops-workspace/secrets/argocd-pki"
export ARGOCD_TRUSTED_CLI="$ARGOCD_PKI_DIR/clients/argocd-trusted"
```

The PKI contains separate CA, server and client directories.

Security requirements:

- Private directories use mode 700.
- Private key files use mode 600.
- The Root CA private key remains encrypted.
- The Root CA passphrase is stored separately and securely.
- The Root CA private key must not enter Kubernetes.
- Server private keys must not enter Git.
- Authenticated CLI configurations must not enter Git.
- Private evidence inventories must not enter Git.

The local Root CA is a restricted lab trust anchor.

## 4. Routine Certificate Inspection

Verify the Kubernetes context:

```bash
kubectl config current-context
```

Expected context:

```text
kubernetes-admin@devops-order-platform
```

Inspect the public server certificate:

```bash
openssl x509 \
    -in "$ARGOCD_PKI_DIR/server/argocd-server.crt" \
    -noout \
    -subject \
    -issuer \
    -dates \
    -fingerprint \
    -sha256 \
    -ext subjectAltName
```

Inspect the public Root CA certificate:

```bash
openssl x509 \
    -in "$ARGOCD_PKI_DIR/ca/root-ca.crt" \
    -noout \
    -subject \
    -issuer \
    -dates \
    -fingerprint \
    -sha256
```

Verify the offline certificate chain and hostname:

```bash
openssl verify \
    -x509_strict \
    -CAfile "$ARGOCD_PKI_DIR/ca/root-ca.crt" \
    -purpose sslserver \
    -verify_hostname localhost \
    "$ARGOCD_PKI_DIR/server/argocd-server.crt"
```

These commands do not require the Root CA private key.

## 5. Live TLS Inspection

Use the canonical localhost endpoint.

```bash
timeout 15 openssl s_client \
    -connect localhost:8443 \
    -servername localhost \
    -verify_hostname localhost \
    -verify_return_error \
    -CAfile "$ARGOCD_PKI_DIR/ca/root-ca.crt" \
    -brief \
    < /dev/null
```

Expected results include successful certificate chain
verification and verified peername localhost.

Verify authenticated CLI access:

```bash
"$ARGOCD_TRUSTED_CLI" account get-user-info
```

The trusted wrapper supplies the approved process-specific
CA trust configuration.

Do not bypass failed certificate verification using
insecure client options.

## 6. Certificate Expiration Policy

The following thresholds are proposed for local operation.

| Remaining validity | Action |
| --- | --- |
| More than 90 days | Normal operation |
| 90 days or less | Review certificate inventory |
| 60 days or less | Prepare renewal |
| 30 days or less | Complete renewal |
| 14 days or less | Escalate unresolved renewal |
| 7 days or less | Critical operational priority |
| Expired | Certificate incident response |

The current server certificate should be renewed before
2027-11-13.

Review Root CA validity before issuing any replacement
server certificate.

A replacement server certificate must not outlive its
issuing CA.

Example 30-day expiration check:

```bash
openssl x509 \
    -in "$ARGOCD_PKI_DIR/server/argocd-server.crt" \
    -checkend 2592000 \
    -noout
```

A nonzero exit status requires investigation.

Automated expiration alerts have not yet been configured.

## 7. Server Certificate Renewal

### 7.1 Preflight

Before renewal:

1. Confirm the approved Kubernetes context.
2. Confirm current cluster and Argo CD health.
3. Verify existing certificate identity and expiration.
4. Verify Root CA validity and integrity.
5. Confirm a recoverable backup of the existing server
   certificate and corresponding private key.
6. Capture the existing TLS Secret identity.
7. Capture protected credential and runtime baselines.
8. Confirm an approved maintenance window.
9. Confirm the recovery procedure and operator access.

Do not begin a controlled replacement without a usable
recovery path.

### 7.2 Generate Replacement Material

Use a separate protected renewal directory.

Do not overwrite the active server private key or
certificate during generation.

Generate a new server private key and CSR.

The replacement certificate must retain the approved DNS
SAN inventory unless a separate endpoint change has been
reviewed and authorized.

Required certificate properties:

- RSA 2048 or an explicitly approved replacement algorithm.
- SHA256 or an explicitly approved replacement signature.
- CA:FALSE.
- Digital Signature and Key Encipherment for the current
  RSA certificate design.
- TLS Web Server Authentication.
- Approved DNS SAN inventory.
- Unique positive certificate serial number.
- Validity within the issuing CA lifetime.

Use the existing approved CA only if its integrity,
validity and trust remain acceptable.

### 7.3 Offline Acceptance

Validate the replacement before any cluster modification:

- Private key validity.
- CSR signature validity.
- Key, CSR and certificate public-key consistency.
- Certificate chain and server purpose.
- Exact approved DNS SAN inventory.
- Positive and negative hostname controls.
- Validity period and issuer expiration.
- Protected local file permissions.

Stop if any acceptance gate fails.

### 7.4 Controlled Deployment

Update the existing dedicated TLS Secret in place using
the approved replacement certificate and key.

Before the update:

- Validate the proposed Secret object.
- Confirm its name, namespace, type and data keys.
- Confirm that no unrelated Secret will be modified.
- Perform server-side dry-run validation.
- Use an approved update method with concurrency protection.
- Avoid storing private key data in last-applied annotations.

Do not delete and recreate the existing Secret as the
routine renewal method.

Do not modify the Root CA trust configuration when renewing
a server certificate under the same trusted CA.

The exact renewal update command must be reviewed against
the live object and rehearsed before execution.

### 7.5 Certificate Activation

After updating the Secret, verify the certificate actually
presented by the live Argo CD endpoint.

Do not assume that a successful Secret update establishes
successful certificate activation.

If the new certificate is not presented:

1. Inspect server logs and Secret metadata.
2. Confirm the deployed certificate identity.
3. Confirm the expected certificate selection behavior.
4. Investigate automatic reload before restarting.
5. Obtain approval for a controlled server restart if needed.

A controlled restart resolved the original activation
failure, but the exact initial failure cause was not
established.

A single-replica Argo CD server restart can interrupt
administrative access.

### 7.6 Post-renewal Acceptance

Verify:

- Strict live certificate chain verification.
- Hostname verification.
- Exact replacement certificate identity.
- Trusted browser and CLI access.
- Expected negative trust and hostname controls.
- Protected credential preservation.
- Helm release preservation.
- Pod and persistent storage regression.
- Network policy preservation within the captured scope.
- Application and observability health.

Record the replacement certificate expiration and update
the operational inventory.

Retire superseded private key material according to the
approved retention and recovery policy.

## 8. Root CA Renewal or Replacement

Root CA replacement is a separate trust migration.

It is not equivalent to routine server certificate renewal.

The migration requires:

1. Generation and protection of the replacement CA.
2. Independent verification of its identity.
3. Controlled distribution of the new public CA certificate.
4. Client trust preparation.
5. Replacement server certificate issuance.
6. Controlled deployment and live validation.
7. Retirement of the previous CA trust after successful
   migration.

Do not remove the existing trusted CA prematurely during
a planned trust transition.

If CA compromise is suspected, use incident response
rather than routine overlapping trust migration.

## 9. Certificate Recovery

### 9.1 Server Certificate Failure

If a replacement certificate fails activation or validation:

- Stop further configuration changes.
- Preserve failure evidence.
- Confirm the existing administrative Kubernetes access.
- Inspect the dedicated TLS Secret and live certificate.
- Determine whether the previous certificate and key are
  still valid, uncompromised and trusted.

If rollback is appropriate, restore the previously approved
certificate and corresponding key to the dedicated TLS
Secret using a reviewed controlled update.

Verify the restored live certificate before declaring
recovery complete.

Do not restore obsolete TLS fields to argocd-secret as
the routine recovery mechanism.

Do not delete the dedicated TLS Secret to force fallback.

### 9.2 Root CA Private Key Loss

Existing valid server certificates may remain usable until
expiration if the trusted CA certificate is available.

Future certificate issuance requires recovery of the
encrypted CA private key or a controlled CA replacement.

### 9.3 Root CA Compromise

Treat suspected CA private key compromise as a security
incident.

The response must include assessment of affected
certificates, replacement trust establishment, replacement
certificate issuance and removal of compromised trust.

### 9.4 Server Private Key Compromise

Replace the affected server key and certificate.

Do not roll back to a compromised private key.

The current local PKI does not implement an independently
validated certificate revocation infrastructure.

## 10. Backup and Evidence Retention

Maintain a protected backup of:

- Encrypted Root CA private key.
- Root CA public certificate.
- CA and server certificate configuration.
- Current server certificate and private key.
- Approved recovery certificate material where applicable.
- Certificate lifecycle records.
- Protected acceptance evidence.

Backup storage must be encrypted and access controlled.

Maintain an independent off-host copy.

Do not store the CA passphrase alongside the encrypted
private key backup without separate protection.

Verify backup integrity and rehearse restoration in an
isolated environment.

Temporary audit directories are not durable backup storage.

Persistent local TLS evidence retention has been completed.

The retained evidence is located under:

```text
$HOME/devops-workspace/audit-evidence/
  devops-order-platform/gitops/argocd/trusted-tls/
  phase-15.13.5.8/
```

The accepted retention inventory contains 141 original
evidence files and three retention metadata files.

Verify the retained evidence using its relative-path
checksum manifest:

```bash
(
    set -euo pipefail

    retention="$HOME/devops-workspace/audit-evidence"
    retention="$retention/devops-order-platform/gitops/argocd"
    retention="$retention/trusted-tls/phase-15.13.5.8"

    cd "$retention/evidence"

    sha256sum --quiet -c ../SHA256SUMS

    echo "[PASS] Retained TLS evidence integrity"
)
```

The retained evidence remains restricted operational
material and must not be published to Git.

Historical manifests containing absolute temporary paths
are preserved for historical accuracy. Use the new
relative-path manifest for portable verification.

Persistent local retention is not an independent backup.

Filesystem encryption remains unverified. Encrypted
off-host backup and restoration testing remain pending.

## 11. Troubleshooting Matrix

| Symptom | Investigation |
| --- | --- |
| Unknown certificate authority | Verify approved CA and client trust |
| Hostname mismatch | Verify canonical endpoint and DNS SAN |
| Expired certificate | Inspect validity and system clock |
| Original certificate still presented | Inspect Secret identity and reload behavior |
| CLI succeeds only with insecure mode | Reject configuration and repair trust |
| Port-forward connection refused | Inspect listener, Service and server pod |
| Secret update rejected | Inspect context, authorization and object validation |
| Certificate and key mismatch | Stop deployment and verify public-key consistency |
| Unexpected workload restart | Compare runtime baseline and investigate |
| Unexpected credential changes | Stop and perform protected Secret reconciliation |

Do not expose passwords, tokens, private keys or raw
Secret values while collecting troubleshooting evidence.

## 12. Operational Status

| Procedure | Status |
| --- | --- |
| Initial certificate deployment | Validated |
| Strict TLS verification | Validated |
| Trusted CLI access | Validated |
| Browser trust | Operator validated |
| Runtime regression | Validated |
| Routine certificate renewal | Not rehearsed |
| Root CA replacement | Not rehearsed |
| Certificate rollback | Not rehearsed |
| Persistent local evidence retention | Validated |
| Encrypted off-host backup | Pending |
| Backup restoration | Not tested |
| Expiration monitoring | Not implemented |

Review this runbook after each certificate lifecycle event.

Update the operational status only after the corresponding
procedure has been executed and accepted.
