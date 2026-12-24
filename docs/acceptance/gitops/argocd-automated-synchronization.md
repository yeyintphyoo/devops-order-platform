# Argo CD Automated Synchronization Acceptance

## Acceptance status

- Phase: 15.13.11 — Automated Synchronization
- Technical acceptance date: 2026-12-24
- Status: Accepted
- Approved revision: `7a5344ff844b0b290df2b2825d4751ace525ca84`

## Objective

Introduce automated Git-driven synchronization through isolated
functional testing and controlled production adoption while preserving
existing ownership, storage, security and availability boundaries.

## Isolated functional experiments

| Experiment | Result |
|---|---|
| Automatic initial synchronization | Passed |
| Automatic synchronization of Git changes | Passed |
| Original ConfigMap identity preservation | Passed |
| Automatic operation attribution | Passed |
| Production Application isolation | Passed |
| Complete temporary resource cleanup | Passed |

The initial fixture revision was `9042aeb` and the updated fixture
revision was `1042f1e`.

Both operations succeeded and were initiated automatically.
The ConfigMap was updated in place without changing its Kubernetes UID.

Automatic pruning, self-healing and empty application automation
were disabled. Both fixture revisions passed GitOps Configuration CI.

## Protected main branch

Main branch protection was introduced before production adoption.

The approved policy includes:

- Pull request enforcement.
- Required GitOps Configuration validation.
- Strict required status checks.
- GitHub Actions check-provider association.
- Administrator enforcement.
- Disabled force pushes.
- Disabled branch deletions.

The required check is `Validate GitOps Configuration`.

The workflow validates all pull requests, including documentation-only
changes, to prevent required checks from being skipped by path filters.

The CI preparation change was accepted through PR #1.

## Production synchronization policy

Controlled production adoption was accepted through PR #2.

| Application | Synchronization | Auto prune | Self-heal |
|---|---|---|---|
| observability-local | Automated | Disabled | Disabled |
| order-platform-local | Manual | Disabled | Disabled |
| platform-bootstrap-local | Manual | Disabled | Disabled |

The approved observability synchronization policy is:

    syncPolicy:
      automated:
        enabled: true
        prune: false
        selfHeal: false
        allowEmpty: false
      syncOptions:
        - FailOnSharedResource=true

The security validator permits this exact automated policy for
observability-local only.

All 28 security policy tests passed.
GitOps overlay validation and AppProject resource coverage passed.

## Production activation

Activation occurred after successful required PR checks,
protected rebase merge, successful post-merge CI,
native Argo CD convergence and Kubernetes server-side dry-run verification.

No workload manifest changes were introduced.
No unexpected synchronization operation was observed.

The production Application was already synchronized when
automation was enabled. Functional automated deployment behavior
was demonstrated separately in the disposable lab.

## Production preservation

| Verification | Accepted result |
|---|---|
| Argo CD Applications | 3/3 Synced and Healthy |
| Original managed resource identities | 91/91 |
| Unique tracking identities | 91/91 |
| Protected production resources | 9/9 |
| Persistent volumes | 7/7 Bound and Retain |
| Kubernetes nodes | 3/3 Ready |
| StatefulSets | 3/3 Ready |
| Initialization Jobs | 2/2 Completed |
| Native Argo CD differences | Zero for all three Applications |
| Business service endpoints | 4/4 HTTP 200 |

Original ownership distribution:

| Application | Resources |
|---|---:|
| observability-local | 46 |
| order-platform-local | 43 |
| platform-bootstrap-local | 2 |
| Total | 91 |

Backend liveness, readiness, product catalog and Grafana health
were verified through the existing Cilium Gateways.

## Evidence and cleanup

All temporary Kubernetes lab resources, fixture branches and
implementation worktrees were removed.

Accepted evidence was checksummed and retained in a private,
durable archive outside the repository.

Raw operational evidence and credentials are not published.

## Operational boundaries

Automated pruning and self-healing remain disabled.

Production automated synchronization is authorized only for
observability-local.

Expansion to other Applications requires separate approval
and validation through protected main.

## Next phase

Phase 15.13.12 — Automated Self-Healing.
