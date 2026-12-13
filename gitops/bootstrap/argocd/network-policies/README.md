# Argo CD Network Security

## Purpose

This directory defines the declarative network security
configuration for the Argo CD control plane in the local
DevOps Order Platform Kubernetes environment.

The design follows default-deny isolation with explicit
authorization for required component communication.

## Environment

| Component | Version |
|---|---|
| Kubernetes | v1.36.7 |
| Cilium | v1.20.5 |
| Helm | v3.18.4 |
| Argo CD Helm chart | 10.20.6 |
| Argo CD | v3.6.4 |
| Namespace | argocd |

Cilium policy enforcement and DNS proxy support are required.

The CiliumNetworkPolicy resources are not portable to a
Kubernetes cluster without the corresponding Cilium support.

## Security Architecture

All Pods in the argocd namespace are selected by the
default-deny policy for both ingress and egress.

Additional policies explicitly authorize the required
internal and external communication paths.

    Argo CD Server -----------+
    Application Controller ---+----> Redis TCP 6379
    Repository Server --------+

    Argo CD Server -----------+
    Application Controller ---+
    ApplicationSet Controller +----> Repo Server TCP 8081
    Notifications Controller -+

    Authorized components ---------> CoreDNS UDP/TCP 53
    Authorized components ---------> Kubernetes API TCP 6443
    Repository Server -------------> github.com TCP 443

NetworkPolicies are additive. The default-deny policy
establishes isolation, while applicable allow policies
authorize specific communication paths.

## Policy Inventory

| File | Kind | Responsibility |
|---|---|---|
| default-deny.yaml | NetworkPolicy | Namespace-wide ingress and egress isolation |
| allow-dns.yaml | NetworkPolicy | DNS access for authorized components |
| allow-redis-ingress.yaml | NetworkPolicy | Authorized ingress to Redis |
| allow-redis-egress.yaml | NetworkPolicy | Authorized egress to Redis |
| allow-repo-server-ingress.yaml | NetworkPolicy | Authorized ingress to Repo Server |
| allow-repo-server-egress.yaml | NetworkPolicy | Authorized egress to Repo Server |
| allow-kube-apiserver.yaml | CiliumNetworkPolicy | Kubernetes API egress |
| allow-git-egress.yaml | CiliumNetworkPolicy | DNS-aware GitHub HTTPS egress |

Total: six Kubernetes NetworkPolicies and two
CiliumNetworkPolicies.

## Authorization Matrix

| Source | Destination | Protocol | Port |
|---|---|---|---|
| Server | Redis | TCP | 6379 |
| Application Controller | Redis | TCP | 6379 |
| Repo Server | Redis | TCP | 6379 |
| Server | Repo Server | TCP | 8081 |
| Application Controller | Repo Server | TCP | 8081 |
| ApplicationSet Controller | Repo Server | TCP | 8081 |
| Notifications Controller | Repo Server | TCP | 8081 |
| Server | CoreDNS | UDP/TCP | 53 |
| Application Controller | CoreDNS | UDP/TCP | 53 |
| ApplicationSet Controller | CoreDNS | UDP/TCP | 53 |
| Notifications Controller | CoreDNS | UDP/TCP | 53 |
| Redis Secret initialization Job | CoreDNS | UDP/TCP | 53 |
| Repo Server | CoreDNS through Cilium DNS proxy | UDP/TCP | 53 |
| Server | Kubernetes API | TCP | 6443 |
| Application Controller | Kubernetes API | TCP | 6443 |
| ApplicationSet Controller | Kubernetes API | TCP | 6443 |
| Notifications Controller | Kubernetes API | TCP | 6443 |
| Redis Secret initialization Job | Kubernetes API | TCP | 6443 |
| Repo Server | github.com | TCP | 443 |

The Kubernetes API Service exposes TCP port 443.
The tested Cilium dataplane enforces the API policy against
the translated API endpoint on TCP port 6443.

Redis has no explicitly authorized new outbound connections.
Return traffic for permitted connections is handled by
stateful network policy enforcement.

## External Repository Access

The repository server is authorized to access github.com
over HTTPS using a Cilium FQDN policy.

DNS requests to CoreDNS are permitted through the Cilium
DNS proxy for the repository server.

The policy restricts destination IPs learned through DNS
and the authorized TCP destination port.

It does not independently enforce Git repository paths,
HTTP authorization, TLS SNI or application-layer identity.

Repository authorization must also be enforced through
Argo CD AppProjects and repository configuration.

## Kubernetes API Access

The Kubernetes API policy uses the Cilium kube-apiserver
entity rather than a fixed API endpoint IP address.

The repository server and Redis are not authorized to
initiate Kubernetes API connections by this policy.

The repository server does not automatically mount a
Kubernetes ServiceAccount token in the accepted configuration.

The Redis Secret initialization hook is included in the
authorized API clients to support Helm installation and
upgrade operations.

## Ownership

Helm manages the Argo CD control plane resources.

The custom network security policies are managed separately
through this Kustomize directory.

All nine Helm networkPolicy.create settings are disabled
in values-local.yaml.

The accepted Helm revision contains no NetworkPolicy,
CiliumNetworkPolicy or CiliumClusterwideNetworkPolicy resources.

The custom policies are not currently managed by an
Argo CD Application.

## Validation

Run from the repository root:

    kubectl kustomize gitops/bootstrap/argocd/network-policies

Review the rendered resources before deployment.

With the intended Kubernetes context and required CRDs:

    kubectl apply --dry-run=server --validate=strict \
      -k gitops/bootstrap/argocd/network-policies

The dry-run does not persist resource changes.

## Deployment Safety

Do not treat the custom policies and Helm configuration as
independent changes during an existing release migration.

A controlled transition must account for:

- Existing Helm-generated NetworkPolicies.
- Redis Secret initialization hook connectivity.
- DNS and external repository access.
- Kubernetes API connectivity.
- Policy enforcement convergence.
- Application and storage preservation.

The accepted migration used a temporary egress allowance
while introducing the custom policies.

The temporary policy was removed before final acceptance.

Do not introduce a permanent unrestricted egress allowance.

A fresh installation or future upgrade must use a reviewed
deployment sequence appropriate to the target environment.

## Operational Verification

Read-only policy inventory:

    kubectl -n argocd get networkpolicies
    kubectl -n argocd get ciliumnetworkpolicies
    kubectl get ciliumclusterwidenetworkpolicies

Verify Cilium policy validity, endpoint enforcement and
required connectivity after policy changes.

The accepted local deployment contains:

- Six Kubernetes NetworkPolicies.
- Two valid CiliumNetworkPolicies.
- No CiliumClusterwideNetworkPolicies.
- Six permanent Argo CD endpoints with ingress and
  egress policy enforcement enabled.

## Security Boundaries

The following limitations apply:

- IPv6 isolation was not independently tested.
- Wildcard DNS queries remain permitted for Repo Server.
- FQDN authorization is not repository-path authorization.
- Host-network and node-originated traffic require separate
  consideration under Cilium host and localhost behavior.
- Kubernetes NetworkPolicies do not replace application
  authentication, Kubernetes RBAC or TLS verification.
- Actual Argo CD manifest generation and synchronization
  remain subject to subsequent acceptance.
- Metrics collection requires explicitly reviewed access
  before future monitoring integration.

## Acceptance Evidence

See:

[Argo CD Network Security Acceptance](../../../../docs/acceptance/gitops/argocd-network-security.md)

Raw runtime evidence and credential verification artifacts
must remain outside the public Git repository.
