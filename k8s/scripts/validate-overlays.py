#!/usr/bin/env python3

"""Validate local Kubernetes GitOps overlays."""

import re
import shutil
import subprocess
from pathlib import Path

import yaml

from validate_argocd import validate_argocd


ROOT = Path(__file__).resolve().parents[2]

OVERLAYS = {
    "bootstrap": ROOT / "k8s/overlays/local/bootstrap",
    "order-platform": ROOT / "k8s/overlays/local/order-platform",
    "observability": ROOT / "k8s/overlays/local/observability",
}

WAVE = "argocd.argoproj.io/sync-wave"
HOOK = "argocd.argoproj.io/hook"
HOOK_DELETE = "argocd.argoproj.io/hook-delete-policy"
SYNC_OPTIONS = "argocd.argoproj.io/sync-options"

APP_IMAGE = re.compile(
    r"ghcr\.io/yeyintphyoo/devops-order-platform"
    r"@sha256:[0-9a-f]{64}"
)

RBAC_EXCEPTIONS = {
    ("Role", "prometheus-discovery"),
    ("RoleBinding", "prometheus-discovery"),
    ("Role", "alloy-discovery"),
    ("RoleBinding", "alloy-discovery"),
}

APPLICATION_DEPLOYMENTS = {
    "backend",
    "publisher",
    "consumer",
    "outbox-exporter",
}

INITIALIZATION_JOBS = {
    "database-migration",
    "rabbitmq-topology-init",
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def resolve_kustomize():
    standalone = shutil.which("kustomize")

    if standalone:
        return [standalone, "build"]

    kubectl = shutil.which("kubectl")

    if kubectl:
        return [kubectl, "kustomize"]

    raise RuntimeError(
        "Kustomize is unavailable. Install standalone Kustomize "
        "or kubectl with embedded Kustomize."
    )


def render(path):
    command = resolve_kustomize()

    output = subprocess.check_output(
        [*command, str(path)],
        text=True,
    )

    return [
        resource
        for resource in yaml.safe_load_all(output)
        if isinstance(resource, dict)
    ]


def identity(resource):
    metadata = resource["metadata"]
    api = resource["apiVersion"]
    group = api.split("/")[0] if "/" in api else ""

    return (
        group,
        resource["kind"],
        metadata.get("namespace", ""),
        metadata["name"],
    )


def validate_boundary(overlay, resource):
    _, kind, namespace, name = identity(resource)

    if overlay == "bootstrap":
        require(
            kind == "Namespace"
            and not namespace
            and name in {"order-platform", "observability"},
            f"Unexpected bootstrap resource: {kind}/{name}",
        )

    elif overlay == "order-platform":
        require(
            namespace == "order-platform",
            f"Application namespace violation: {kind}/{name}",
        )

    elif overlay == "observability":
        allowed = (
            namespace == "observability"
            or (
                namespace == "order-platform"
                and (kind, name) in RBAC_EXCEPTIONS
            )
        )

        require(
            allowed,
            f"Observability namespace violation: {kind}/{name}",
        )


def validate_lifecycle(resource):
    kind = resource["kind"]
    metadata = resource["metadata"]

    if kind not in {
        "Namespace",
        "StatefulSet",
        "PersistentVolumeClaim",
    }:
        return

    annotations = metadata.get("annotations", {})

    options = {
        option.strip()
        for option in annotations.get(SYNC_OPTIONS, "").split(",")
    }

    require(
        {"Prune=false", "Delete=false"}.issubset(options),
        f"Missing lifecycle protection: {kind}/{metadata['name']}",
    )

    if kind == "StatefulSet":
        retention = resource["spec"].get(
            "persistentVolumeClaimRetentionPolicy", {}
        )

        require(
            retention.get("whenDeleted") == "Retain"
            and retention.get("whenScaled") == "Retain",
            f"Unsafe PVC retention: {metadata['name']}",
        )


def application_image(resource):
    containers = resource["spec"]["template"]["spec"]["containers"]

    require(
        len(containers) == 1,
        f"Unexpected container inventory: {identity(resource)}",
    )

    image = containers[0]["image"]

    require(
        APP_IMAGE.fullmatch(image),
        f"Application image is not digest pinned: {identity(resource)}",
    )

    return image


def main():
    identities = set()
    rendered_overlays = {}
    deployment_images = {}
    jobs = set()
    exceptions = set()
    namespaces = set()

    for overlay, path in OVERLAYS.items():
        resources = render(path)
        rendered_overlays[overlay] = resources

        require(resources, f"Empty overlay: {overlay}")

        for resource in resources:
            key = identity(resource)
            _, kind, namespace, name = key

            require(
                key not in identities,
                f"Duplicate resource identity: {key}",
            )

            identities.add(key)

            validate_boundary(overlay, resource)

            require(
                kind != "Secret",
                f"Secret manifest prohibited: {key}",
            )

            annotations = resource["metadata"].get("annotations", {})

            require(
                isinstance(annotations.get(WAVE), str)
                and re.fullmatch(r"-?\d+", annotations[WAVE]),
                f"Invalid or missing sync wave: {key}",
            )

            validate_lifecycle(resource)

            if overlay == "bootstrap":
                namespaces.add(name)

            if (
                overlay == "observability"
                and namespace == "order-platform"
            ):
                exceptions.add((kind, name))

            if overlay != "order-platform":
                continue

            if kind == "Deployment" and name in APPLICATION_DEPLOYMENTS:
                deployment_images[name] = application_image(resource)

                if name == "backend":
                    require(
                        "replicas" not in resource["spec"],
                        "Backend replicas must remain HPA-managed",
                    )

            if kind == "Job" and name in INITIALIZATION_JOBS:
                jobs.add(name)

                application_image(resource)

                require(
                    HOOK not in annotations
                    and HOOK_DELETE not in annotations,
                    f"Initialization hook enabled during adoption: {name}",
                )

                require(
                    annotations[WAVE] == "-5",
                    f"Unexpected initialization wave: {name}",
                )

        print(f"[PASS] {overlay}: {len(resources)} resources")

    require(
        namespaces == {"order-platform", "observability"},
        "Incomplete bootstrap namespace inventory",
    )

    require(
        exceptions == RBAC_EXCEPTIONS,
        "Cross-namespace RBAC inventory mismatch",
    )

    require(
        set(deployment_images) == APPLICATION_DEPLOYMENTS,
        "Incomplete application Deployment inventory",
    )

    require(
        len(set(deployment_images.values())) == 1,
        "Application Deployment image digest mismatch",
    )

    require(
        jobs == INITIALIZATION_JOBS,
        "Incomplete initialization Job inventory",
    )

    print(f"[PASS] Unique resource identities: {len(identities)}")
    print("[PASS] Namespace ownership boundaries")
    print("[PASS] Cross-namespace RBAC exceptions: 4/4")
    print("[PASS] Application Deployment image consistency: 4/4")
    print("[PASS] Initialization Job adoption strategy: 2/2")
    print("[PASS] Backend HPA ownership")
    print("[PASS] Stateful resource lifecycle protection")
    print("[PASS] Explicit synchronization waves")
    print("[PASS] No rendered Secret resources")
    print("[PASS] GitOps overlay validation completed")

    validate_argocd(ROOT, render, rendered_overlays)


if __name__ == "__main__":
    main()
