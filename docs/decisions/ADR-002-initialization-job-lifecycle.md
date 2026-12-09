# ADR-002: Initialization Job Lifecycle

- Date: 2026-12-09
- Status: Accepted
- Scope: Database migration and RabbitMQ topology initialization

## Context

The platform uses two Kubernetes initialization Jobs:

- database-migration
- rabbitmq-topology-init

Both Jobs have already completed successfully in the
existing Kubernetes environment.

Kubernetes Job Pod templates contain immutable fields.

Changing the image or Pod template of an existing completed
Job may result in an immutable-field rejection.

Argo CD hook execution can also cause an existing named Job
to be deleted and recreated.

## Decision

Initially adopt both completed Jobs as ordinary resources.

The base definitions retain the intended future hook configuration:

- Hook phase: Sync.
- Synchronization wave: -5.
- Hook deletion policy: BeforeHookCreation.

The local adoption overlay temporarily removes the hook
and hook deletion policy annotations.

Application image replacements exclude both Jobs.

## Safety Requirements

- Verify both completed Jobs exist before initial synchronization.
- Preserve existing Job identities and specifications.
- Do not use forced resource replacement.
- Do not rerun initialization Jobs without release authorization.
- Review migration compatibility before application releases.
- Review RabbitMQ topology compatibility before topology changes.

## Validation Evidence

Both original Jobs remained completed.

Server dry-run validation preserved their specifications.

An isolated application image replacement test changed
four Deployments while preserving both Job definitions.

## Consequences

Application adoption does not require intentional
initialization Job execution.

A missing ordinary Job could still be created during
synchronization.

Hook execution and failure recovery must be validated
during a controlled future release.

Database schema rollback is not automatically coupled
to application image rollback.
