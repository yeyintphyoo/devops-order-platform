"""Validate the local Argo CD security and Application architecture."""

REPOSITORY = (
    "https://github.com/yeyintphyoo/devops-order-platform.git"
)

SERVER = "https://kubernetes.default.svc"

API_VERSION = "argoproj.io/v1alpha1"

APPLICATIONS = {
    "platform-bootstrap-local": (
        "platform-bootstrap",
        "bootstrap",
        "order-platform",
    ),
    "order-platform-local": (
        "order-platform",
        "order-platform",
        "order-platform",
    ),
    "observability-local": (
        "observability",
        "observability",
        "observability",
    ),
}

ORDER_PLATFORM_KINDS = {
    ("", "ConfigMap"),
    ("", "Service"),
    ("apps", "Deployment"),
    ("apps", "StatefulSet"),
    ("autoscaling", "HorizontalPodAutoscaler"),
    ("batch", "Job"),
    ("cilium.io", "CiliumNetworkPolicy"),
    ("gateway.networking.k8s.io", "Gateway"),
    ("gateway.networking.k8s.io", "HTTPRoute"),
    ("networking.k8s.io", "NetworkPolicy"),
    ("policy", "PodDisruptionBudget"),
}

OBSERVABILITY_KINDS = {
    ("", "ConfigMap"),
    ("", "PersistentVolumeClaim"),
    ("", "Service"),
    ("", "ServiceAccount"),
    ("apps", "DaemonSet"),
    ("apps", "Deployment"),
    ("cilium.io", "CiliumNetworkPolicy"),
    ("gateway.networking.k8s.io", "Gateway"),
    ("gateway.networking.k8s.io", "HTTPRoute"),
    ("networking.k8s.io", "NetworkPolicy"),
    ("rbac.authorization.k8s.io", "Role"),
    ("rbac.authorization.k8s.io", "RoleBinding"),
}

RBAC_EXCEPTIONS = {
    ("rbac.authorization.k8s.io", "Role", "prometheus-discovery"),
    ("rbac.authorization.k8s.io", "RoleBinding", "prometheus-discovery"),
    ("rbac.authorization.k8s.io", "Role", "alloy-discovery"),
    ("rbac.authorization.k8s.io", "RoleBinding", "alloy-discovery"),
}


def require(condition, message):
    """Raise a validation error when a policy is violated."""
    if not condition:
        raise RuntimeError(message)


def destination(namespace):
    return {
        "server": SERVER,
        "namespace": namespace,
    }


def kind_rules(kinds):
    return [
        {"group": group, "kind": kind}
        for group, kind in sorted(kinds)
    ]


def expected_projects():
    """Return the approved local AppProject policy specifications."""
    return {
        "default": {
            "description": (
                "Restricted default project with no deployment authority"
            ),
            "sourceRepos": [],
            "destinations": [],
            "clusterResourceWhitelist": [],
            "namespaceResourceBlacklist": [
                {"group": "*", "kind": "*"},
            ],
        },
        "platform-bootstrap": {
            "description": "Manage approved platform namespace foundations",
            "sourceRepos": [REPOSITORY],
            "destinations": [destination("order-platform")],
            "clusterResourceWhitelist": [
                {
                    "group": "",
                    "kind": "Namespace",
                    "name": "order-platform",
                },
                {
                    "group": "",
                    "kind": "Namespace",
                    "name": "observability",
                },
            ],
            "namespaceResourceBlacklist": [
                {"group": "*", "kind": "*"},
            ],
        },
        "order-platform": {
            "description": "Manage Order Platform business application workloads",
            "sourceRepos": [REPOSITORY],
            "destinations": [destination("order-platform")],
            "clusterResourceWhitelist": [],
            "namespaceResourceWhitelist": kind_rules(
                ORDER_PLATFORM_KINDS
            ),
        },
        "observability": {
            "description": (
                "Manage observability workloads and application discovery RBAC"
            ),
            "sourceRepos": [REPOSITORY],
            "destinations": [
                destination("observability"),
                destination("order-platform"),
            ],
            "clusterResourceWhitelist": [],
            "namespaceResourceWhitelist": kind_rules(
                OBSERVABILITY_KINDS
            ),
        },
    }


def canonical(value):
    """Normalize ordering while preserving fields and empty lists."""
    if isinstance(value, dict):
        return tuple(
            (key, canonical(item))
            for key, item in sorted(value.items())
        )

    if isinstance(value, list):
        return tuple(
            sorted(
                (canonical(item) for item in value),
                key=repr,
            )
        )

    return value


def index_resources(resources, kind, expected_names):
    """Validate resource envelopes and reject duplicate identities."""
    indexed = {}

    for resource in resources:
        require(
            resource.get("apiVersion") == API_VERSION,
            f"Unexpected API version: {resource}",
        )

        require(
            resource.get("kind") == kind,
            f"Unexpected resource kind: {resource.get('kind')}",
        )

        require(
            set(resource) == {
                "apiVersion",
                "kind",
                "metadata",
                "spec",
            },
            f"Unexpected top-level fields in {kind}",
        )

        metadata = resource["metadata"]
        name = metadata.get("name")

        require(
            metadata == {
                "name": name,
                "namespace": "argocd",
            },
            f"Unexpected metadata: {kind}/{name}",
        )

        require(
            name not in indexed,
            f"Duplicate {kind}: {name}",
        )

        indexed[name] = resource["spec"]

    require(
        set(indexed) == set(expected_names),
        f"Unexpected {kind} inventory: {sorted(indexed)}",
    )

    return indexed


def validate_projects(resources):
    expected = expected_projects()

    projects = index_resources(
        resources,
        "AppProject",
        expected,
    )

    for name, spec in projects.items():
        require(
            canonical(spec) == canonical(expected[name]),
            f"AppProject policy mismatch: {name}",
        )

    return projects


def expected_application(name):
    project, overlay, namespace = APPLICATIONS[name]

    sync_policy = {
        "syncOptions": [
            "FailOnSharedResource=true",
        ],
    }

    if name == "observability-local":
        sync_policy["automated"] = {
            "enabled": True,
            "prune": False,
            "selfHeal": False,
            "allowEmpty": False,
        }

    return {
        "project": project,
        "source": {
            "repoURL": REPOSITORY,
            "targetRevision": "main",
            "path": f"k8s/overlays/local/{overlay}",
        },
        "destination": destination(namespace),
        "syncPolicy": sync_policy,
    }


def validate_applications(resources, projects):
    applications = index_resources(
        resources,
        "Application",
        APPLICATIONS,
    )

    for name, spec in applications.items():
        require(
            spec == expected_application(name),
            f"Application configuration mismatch: {name}",
        )

        project_name = spec["project"]

        require(
            project_name in projects,
            f"Unknown AppProject: {project_name}",
        )

        project = projects[project_name]

        require(
            spec["source"]["repoURL"] in project["sourceRepos"],
            f"Repository not authorized: {name}",
        )

        require(
            spec["destination"] in project["destinations"],
            f"Destination not authorized: {name}",
        )

    return applications


def rule_matches(rule, group, kind, name):
    """Match the exact approved rules and the explicit deny-all rule."""
    return (
        rule["group"] in {group, "*"}
        and rule["kind"] in {kind, "*"}
        and rule.get("name", name) == name
    )


def resource_permitted(project, resource):
    """Check compatibility with the approved local project policies.

    This intentionally does not implement general Argo CD glob semantics.
    It is used only with the exact policies accepted by validate_projects.
    """
    metadata = resource["metadata"]
    api_version = resource["apiVersion"]

    group = (
        api_version.split("/", 1)[0]
        if "/" in api_version
        else ""
    )

    kind = resource["kind"]
    name = metadata["name"]
    namespace = metadata.get("namespace", "")

    def matches(rules):
        return any(
            rule_matches(rule, group, kind, name)
            for rule in rules
        )

    if not namespace:
        return (
            matches(project.get("clusterResourceWhitelist", []))
            and not matches(
                project.get("clusterResourceBlacklist", [])
            )
        )

    if destination(namespace) not in project["destinations"]:
        return False

    if matches(project.get("namespaceResourceBlacklist", [])):
        return False

    whitelist = project.get("namespaceResourceWhitelist")

    return whitelist is None or matches(whitelist)


def validate_resource_coverage(projects, applications, overlays):
    """Check each intended resource against its assigned AppProject."""
    seen = set()
    exceptions = set()
    counts = {}

    for name, spec in applications.items():
        project_name, overlay, _ = APPLICATIONS[name]

        project = projects[project_name]
        resources = overlays[overlay]

        require(resources, f"Empty Application overlay: {name}")

        for resource in resources:
            metadata = resource["metadata"]
            api_version = resource["apiVersion"]

            group = (
                api_version.split("/", 1)[0]
                if "/" in api_version
                else ""
            )

            kind = resource["kind"]
            namespace = metadata.get("namespace", "")
            resource_name = metadata["name"]

            identity = (
                group,
                kind,
                namespace,
                resource_name,
            )

            require(
                identity not in seen,
                f"Shared resource identity: {identity}",
            )

            seen.add(identity)

            require(
                resource_permitted(project, resource),
                f"Resource not authorized by {project_name}: {identity}",
            )

            if (
                project_name == "observability"
                and namespace == "order-platform"
            ):
                exception = (group, kind, resource_name)

                require(
                    exception in RBAC_EXCEPTIONS,
                    f"Unexpected cross-namespace resource: {identity}",
                )

                exceptions.add(exception)

        counts[name] = len(resources)

    require(
        exceptions == RBAC_EXCEPTIONS,
        "Cross-namespace RBAC inventory mismatch",
    )

    return counts


def validate_argocd(root, render, overlays):
    """Validate rendered Argo CD configuration and resource coverage."""
    projects = validate_projects(
        render(root / "gitops/projects")
    )

    applications = validate_applications(
        render(root / "gitops/applications/local"),
        projects,
    )

    counts = validate_resource_coverage(
        projects,
        applications,
        overlays,
    )

    print("[PASS] Exact AppProject policies: 4/4")
    print("[PASS] Restricted default project")
    print("[PASS] Named cluster-scoped Namespace authorization")
    print("[PASS] Exact Application configurations: 3/3")
    print("[PASS] Application-to-AppProject relationships")
    print("[PASS] Approved source repositories and destinations")
    print("[PASS] Approved synchronization policy safety")
    print("[PASS] Shared resource protection configured")
    print("[PASS] No cascading deletion finalizers")
    print("[PASS] Cross-namespace RBAC exceptions: 4/4")

    for name, count in sorted(counts.items()):
        print(f"[PASS] {name}: {count}/{count} resources authorized")

    total = sum(counts.values())

    print(f"[PASS] AppProject resource coverage: {total}/{total}")
    print("[PASS] Argo CD configuration validation completed")

    return counts
