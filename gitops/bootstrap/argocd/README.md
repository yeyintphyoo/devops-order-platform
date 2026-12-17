# Argo CD Bootstrap

## Purpose

Argo CD provides the GitOps continuous delivery control plane
for the DevOps Order Platform.

Argo CD control plane resources are managed by Helm.
Custom network security policies are managed separately
through the network-policies Kustomize directory.

Application workloads will be adopted through separate
Argo CD Applications.

## Local Environment

| Component | Version |
|---|---|
| Kubernetes | v1.36.7 |
| Helm | v3.18.4 |
| Cilium | v1.20.5 |
| Argo CD Helm chart | 10.20.6 |
| Argo CD | v3.6.4 |
| Argo CD CLI | v3.6.4 |
| Local Kustomize | v5.8.1 |
| Argo CD Kustomize | v5.8.3 |

## Installation Configuration

- Release: argocd
- Namespace: argocd
- Availability: standard non-HA
- API exposure: ClusterIP
- API server TLS: enabled
- Anonymous access: disabled
- Initial administrator: enabled
- Resource tracking: annotation
- CRD retention: enabled
- Redis: dedicated standalone instance
- Dex: disabled
- ApplicationSet controller: enabled
- Notifications controller: enabled
- Accepted Helm revision: 5
- Custom Kubernetes NetworkPolicies: 6
- Custom CiliumNetworkPolicies: 2
- Helm-generated NetworkPolicies: disabled

## Chart Supply Chain Verification

Chart repository:

https://argoproj.github.io/argo-helm

Chart version: 10.20.6

Chart SHA-256:

0dca68ac8ccf565d40c56cff2b9e6a2a6495f6ade3754baa4f94e5cf7cfa33ad

Verified PGP signing key fingerprint:

2B8F 22F5 7260 EFA6 7BE1 C582 4B11 F800 CD9D 2252

The chart provenance signature and package checksum were
successfully verified before installation.

Independent confirmation of the publisher signing key
fingerprint was not established in the recorded evidence.

Individual container image signatures were not independently
verified during this installation.

## Installation Procedure

Obtain the pinned Helm chart and its provenance file from
the official repository.

Verify the publisher signing key and chart provenance before
using the package.

Render and review the chart with values-local.yaml before
installation.

After completing the pre-installation checks, install using:

    helm install argocd ./argo-cd-10.20.6.tgz \
      --namespace argocd \
      --create-namespace \
      --values gitops/bootstrap/argocd/values-local.yaml \
      --wait \
      --wait-for-jobs \
      --timeout 10m

The chart package path must point to the verified local artifact.

The example omits --atomic to preserve diagnostic evidence
if installation fails.

The current values file disables Helm-generated network
policies. The installation command alone does not establish
the complete accepted network security configuration.

Review the custom network policy deployment sequence and
initialization hook dependencies before a fresh installation
or migration of an existing release.

The accepted migration is documented in:

[Network Security Acceptance](../../../docs/acceptance/gitops/argocd-network-security.md)

## Resource Allocation

| Component | CPU request | Memory request | CPU limit | Memory limit |
|---|---|---|---|---|
| Application controller | 250m | 512Mi | 1000m | 1Gi |
| Repository server | 200m | 256Mi | 1000m | 1Gi |
| API server | 100m | 128Mi | 500m | 512Mi |
| Redis | 100m | 128Mi | 300m | 256Mi |
| ApplicationSet | 100m | 128Mi | 500m | 256Mi |
| Notifications | 50m | 64Mi | 200m | 256Mi |

Total steady-state requests:

- CPU: 800m
- Memory: 1216Mi

Total steady-state limits:

- CPU: 3500m
- Memory: 3328Mi

Resource sizing will be reviewed after active application
reconciliation begins.

## Initial Access

Use a localhost-only port-forward:

    kubectl -n argocd port-forward \
      --address 127.0.0.1 \
      svc/argocd-server 8443:443

Access the server using HTTPS on localhost port 8443.

Initial administrator credential rotation has been completed.
The initial administrator Secret was removed after rotation.

The canonical local server URL is https://localhost:8443.
The current server certificate is issued by the dedicated
local Root CA. Trusted browser and CLI access have been
validated.

Use the canonical localhost endpoint for hostname verification.
The loopback IP address is not included in the certificate SAN.

Administrative CLI access uses the approved local CA and
dedicated trusted CLI configuration. Do not bypass failed
certificate verification using insecure client options.

Local accounts devops-operator, developer and auditor are
configured with explicit role assignments.

Anonymous access and interactive container execution are
disabled. The built-in administrator remains enabled.

Never commit administrator passwords, authentication tokens,
repository credentials or generated Secret contents.

## Application Ownership

Argo CD is initially installed without registered Applications
or ApplicationSets.

The existing Order Platform and observability workloads are
not automatically adopted during installation.

Initial adoption will use reviewed AppProjects, separate
Applications and controlled manual synchronization.

Automated synchronization, self-healing and pruning remain
deferred until adoption acceptance is complete.

## Security Limitations

This is a dedicated local learning environment, not a hardened
multi-tenant production control plane.

Current limitations include:

- Standard non-HA architecture.
- Broad chart-default controller and server Kubernetes RBAC.
- IPv6 network isolation has not been independently tested.
- Wildcard DNS queries remain permitted for Repo Server.
- FQDN policy does not enforce Git repository paths or TLS SNI.
- Certificate renewal and recovery procedures are not yet rehearsed.
- Encrypted off-host PKI backup remains pending.
- Certificate expiration monitoring is not yet implemented.
- Kubernetes Secret encryption at rest has not been verified.
- Default AppProject restrictions remain pending.
- Version-tagged rather than digest-pinned container images.
- No independent container image signature verification.
- Dedicated Argo CD backup and recovery procedures pending.

Network security acceptance is documented separately.
The accepted configuration uses explicit default-deny ingress
and egress policies with narrowly authorized connectivity.

Additional security controls will be introduced and validated
during subsequent engineering phases.

## Network Security

See [Network Policy Architecture](network-policies/README.md)
for policy inventory, authorization and ownership boundaries.

See [Network Security Acceptance](../../../docs/acceptance/gitops/argocd-network-security.md) for deployment history,
runtime tests and declarative verification.

## Trusted TLS

The Argo CD management endpoint uses a server certificate
issued by a dedicated local Root CA.

The approved management endpoint remains https://localhost:8443.

The dedicated argocd-server-tls Secret is managed separately
from Helm. The Root CA private key remains encrypted and
outside Kubernetes and Git.

Trusted TLS implementation, client trust validation and
runtime regression acceptance are documented in
[Trusted TLS Acceptance](../../../docs/acceptance/gitops/argocd-trusted-tls.md).

Certificate inspection, expiration policy, renewal and
recovery procedures are documented in the
[Certificate Lifecycle Runbook](../../../docs/runbooks/gitops/argocd-certificate-lifecycle.md).

The local PKI is restricted to this learning environment.
It is not a production or organization-wide trust authority.

## AppProject Security Boundaries

After establishing Argo CD installation, network security,
authentication, RBAC, and trusted TLS, dedicated AppProjects
provide application-level deployment authorization.

- [AppProject configuration](../../projects/README.md)
- [Security architecture](../../../docs/architecture/appproject-security.md)
- [Functional acceptance](../../../docs/acceptance/gitops/argocd-appproject-security.md)

Persistent workload Applications are introduced in subsequent
GitOps implementation phases.

## Persistent Application Architecture

The hardened Argo CD installation supports three persistent
Applications using the dedicated AppProjects.

Application registration preserves manual synchronization and
does not request workload adoption.

The Application definitions are maintained separately from
the Argo CD Helm installation.

- [Application definitions](../../applications/README.md)
- [Application architecture](../../../docs/architecture/application-architecture.md)
- [Application acceptance](../../../docs/acceptance/gitops/argocd-application-architecture.md)
