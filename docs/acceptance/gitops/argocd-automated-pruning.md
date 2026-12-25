# Argo CD Controlled Automated Pruning Acceptance

## Acceptance status

- Phase: 15.13.13 — Controlled Automated Pruning
- Technical acceptance date: 2026-12-25
- Status: Accepted
- Approved production baseline: `9ac79d4da1c615c8863a8f83a5e85cbfc7bdff07`

## Objective

Validate automated removal of resources no longer declared in Git,
verify resource-level pruning protection, and evaluate whether
automatic pruning should be enabled in production.

## Isolated laboratory

A temporary Namespace, restricted AppProject, Application and three
disposable ConfigMaps were created exclusively for the experiment.

| Resource | Purpose |
|---|---|
| auto-prune-anchor | Preserve non-empty desired inventory |
| auto-prune-control | Unprotected pruning control |
| auto-prune-protected | Resource protected by Prune=false |

The Application was pinned to immutable fixture revisions.
Each revision passed GitOps Configuration CI before deployment.

## Fixture revision history

| Revision | Commit | Desired inventory |
|---|---|---|
| V1 | `63164c3` | All three ConfigMaps |
| V2 | `afba2ba` | Control removed |
| V3 | `6439710` | Exact V1 inventory restored |
| V4 | `85d99dc` | Anchor retained; both probes removed |

## Automated pruning disabled

Automated synchronization was enabled with pruning, self-healing
and empty application automation disabled.

After transitioning to V2, Argo CD identified the unprotected
control as requiring pruning.

The Application remained OutOfSync and Healthy.

The original control remained live during the 212-second measured
observation window, with its original UID and payload preserved.

No additional synchronization operation occurred.

## Controlled restoration

V3 restored the exact V1 desired inventory.

The Application returned to Synced and Healthy without a new
synchronization operation or resource recreation.

All three original ConfigMap identities were preserved.

No pending prune candidates remained when automatic pruning
was enabled on the temporary Application.

## Automated pruning enabled

The temporary Application policy was changed to:

    automated:
      enabled: true
      prune: true
      selfHeal: false
      allowEmpty: false

The policy change itself did not delete resources.

After explicit authorization and successful V4 CI, the Application
was transitioned to V4.

Argo CD initiated the pruning operation automatically.

| Resource | Accepted outcome |
|---|---|
| auto-prune-control | Automatically pruned |
| auto-prune-protected | Retained by Prune=false |
| auto-prune-anchor | Original identity and payload preserved |

The protected resource remained live despite being absent from
the desired Git inventory.

The Application remained OutOfSync and Healthy as expected.

Independent Kubernetes API verification confirmed that only the
unprotected control had been deleted.

## Production preservation

| Verification | Accepted result |
|---|---|
| Production Applications | 3/3 Synced and Healthy |
| Original resource identities | 91/91 |
| Unique tracking identities | 91/91 |
| Production deletion protections | 9/9 |
| Persistent volumes | 7/7 Bound and Retain |
| Kubernetes nodes | 3/3 Ready |
| Native Argo CD differences | Zero |
| Business service endpoints | 4/4 HTTP 200 |

No production resource deletion or policy modification was
introduced during the laboratory experiments.

## Approved production policy

Following successful functional acceptance, retaining automated
pruning disabled in production was explicitly approved.

| Application | Synchronization | Self-heal | Auto prune |
|---|---|---|---|
| observability-local | Automated | Enabled | Disabled |
| order-platform-local | Manual | Disabled | Disabled |
| platform-bootstrap-local | Manual | Disabled | Disabled |

The existing approved observability policy remains unchanged:

    automated:
      enabled: true
      prune: false
      selfHeal: true
      allowEmpty: false

Automatic deployment and drift correction remain available
without enabling automatic deletion of resources removed from Git.

No production Application manifest or security validator changes
were necessary.

Production pruning remains a separately controlled lifecycle
operation requiring an explicitly authorized resource scope.

## Cleanup and evidence

The temporary Application was removed non-cascadingly.

Both remaining ConfigMaps survived Application deletion before
being explicitly removed within the disposable Namespace.

All temporary Kubernetes lab resources, Git branches and linked
worktrees were removed.

All four fixture revisions and accepted operational evidence
were checksummed and retained in a private durable archive
outside the repository.

Raw operational evidence and credentials are not published.
