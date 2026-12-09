# Kustomize Overlay Design

## 1. Design Objective

Maintain reusable Kubernetes base components while allowing
environment-specific configuration and controlled application releases.

The local environment consists of 21 base components composed
into three independent overlays.

## 2. Overlay Composition

| Overlay | Resource count |
|---|---:|
| bootstrap | 2 |
| order-platform | 43 |
| observability | 46 |
| Total | 91 |

Each base component is assigned to one overlay.

The rendered resource inventory contains no duplicate identities.

## 3. Local Environment

| Setting | Value |
|---|---|
| Application hostname | order.test |
| Grafana hostname | grafana.order.test |
| GatewayClass | cilium |
| Gateway protocol | HTTP |
| StorageClass | local-path |
| Persistent storage capacity | 24Gi |
| Backend minimum replicas | 2 |
| Backend maximum replicas | 6 |
| Backend HPA CPU target | 70% |
| Backend PDB maxUnavailable | 1 |

The backend Deployment intentionally omits spec.replicas
to preserve HPA ownership.

## 4. Synchronization Waves

| Wave | Bootstrap | Application | Observability |
|---:|---:|---:|---:|
| -30 | 2 | 0 | 0 |
| -20 | 0 | 21 | 28 |
| -15 | 0 | 9 | 6 |
| -10 | 0 | 3 | 8 |
| -5 | 0 | 2 | 2 |
| 0 | 0 | 4 | 0 |
| 5 | 0 | 2 | 0 |
| 10 | 0 | 2 | 2 |
| Total | 2 | 43 | 46 |

All 91 desired resources have explicit synchronization waves.

Observability PVCs share the same wave as their consuming
Deployments to avoid a potential WaitForFirstConsumer
dependency deadlock.

## 5. Application Image Management

The approved application release is defined in:

k8s/overlays/local/order-platform/patches/application-release.yaml

The backend Deployment provides the source image reference.

Kustomize replacements propagate the image to:

- Publisher Deployment.
- Consumer Deployment.
- Outbox Exporter Deployment.

The database migration and RabbitMQ topology Jobs are
intentionally excluded from this replacement.

This prevents a normal application release from automatically
modifying the immutable Pod templates of existing completed Jobs.

An isolated synthetic digest test verified:

- Four intended Deployment image changes.
- Two unchanged initialization Jobs.
- Thirty-nine unchanged non-target resources.

No synthetic image was deployed.

## 6. Initialization Job Adoption

The base Job definitions contain Argo CD hook annotations.

The local overlay temporarily removes hook execution and
hook deletion policy annotations.

The Jobs retain synchronization wave -5.

Existing completed Jobs will initially be adopted as ordinary
resources rather than executed as release hooks.

Controlled hook activation is deferred until the appropriate
Argo CD operational validation phase.

## 7. Stateful Resource Protection

Namespaces, StatefulSets and standalone observability PVCs
include Argo CD lifecycle protection annotations.

The three StatefulSets retain their generated PVCs when
deleted or scaled down.

The seven existing platform PersistentVolumes use the
Retain reclaim policy.

The PV reclaim policy is currently managed outside the
application overlays.

These protections reduce accidental deletion risk but do not
provide backups or disaster recovery.

## 8. Environment Expansion

The local overlays retain the current application behavior.

AWS-specific overlays will be designed after the cloud
infrastructure architecture has been established.

Potential environment differences include:

- Gateway implementation.
- DNS and TLS configuration.
- Persistent storage implementation.
- Resource sizing.
- Scaling policies.
- Secret provisioning.
- Network security configuration.

No speculative AWS deployment configuration is introduced
during the local GitOps adoption phase.
