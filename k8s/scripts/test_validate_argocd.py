"""Positive and negative tests for local Argo CD configuration policies."""

import copy
import unittest

from validate_argocd import (
    APPLICATIONS,
    API_VERSION,
    expected_application,
    expected_projects,
    validate_applications,
    validate_projects,
    validate_resource_coverage,
)


def argocd_resource(kind, name, spec):
    return {
        "apiVersion": API_VERSION,
        "kind": kind,
        "metadata": {
            "name": name,
            "namespace": "argocd",
        },
        "spec": copy.deepcopy(spec),
    }


def workload(api_version, kind, name, namespace=None):
    metadata = {"name": name}

    if namespace is not None:
        metadata["namespace"] = namespace

    return {
        "apiVersion": api_version,
        "kind": kind,
        "metadata": metadata,
    }


class ArgoCDPolicyTests(unittest.TestCase):

    def setUp(self):
        self.project_resources = [
            argocd_resource("AppProject", name, spec)
            for name, spec in expected_projects().items()
        ]

        self.application_resources = [
            argocd_resource(
                "Application",
                name,
                expected_application(name),
            )
            for name in APPLICATIONS
        ]

        self.overlays = {
            "bootstrap": [
                workload("v1", "Namespace", "order-platform"),
                workload("v1", "Namespace", "observability"),
            ],
            "order-platform": [
                workload(
                    "apps/v1",
                    "Deployment",
                    "backend",
                    "order-platform",
                ),
                workload(
                    "apps/v1",
                    "StatefulSet",
                    "postgres",
                    "order-platform",
                ),
            ],
            "observability": [
                workload(
                    "apps/v1",
                    "Deployment",
                    "prometheus",
                    "observability",
                ),
                workload(
                    "apps/v1",
                    "DaemonSet",
                    "alloy",
                    "observability",
                ),
            ],
        }

        for name in ("prometheus-discovery", "alloy-discovery"):
            for kind in ("Role", "RoleBinding"):
                self.overlays["observability"].append(
                    workload(
                        "rbac.authorization.k8s.io/v1",
                        kind,
                        name,
                        "order-platform",
                    )
                )

    def project(self, name):
        return next(
            resource
            for resource in self.project_resources
            if resource["metadata"]["name"] == name
        )

    def application(self, name="order-platform-local"):
        return next(
            resource
            for resource in self.application_resources
            if resource["metadata"]["name"] == name
        )

    def validated_projects(self):
        return validate_projects(self.project_resources)

    def validated_applications(self):
        return validate_applications(
            self.application_resources,
            self.validated_projects(),
        )

    def validate_coverage(self):
        projects = self.validated_projects()
        applications = self.validated_applications()

        return validate_resource_coverage(
            projects,
            applications,
            self.overlays,
        )

    def reject_project(self, message="AppProject policy mismatch"):
        with self.assertRaisesRegex(RuntimeError, message):
            self.validated_projects()

    def reject_application(
        self,
        message="Application configuration mismatch",
    ):
        with self.assertRaisesRegex(RuntimeError, message):
            self.validated_applications()

    def reject_coverage(self, message):
        with self.assertRaisesRegex(RuntimeError, message):
            self.validate_coverage()

    # Positive configuration tests.

    def test_p01_approved_projects(self):
        projects = self.validated_projects()
        self.assertEqual(len(projects), 4)

    def test_p02_approved_applications(self):
        applications = self.validated_applications()
        self.assertEqual(len(applications), 3)

    def test_p03_approved_resource_coverage(self):
        counts = self.validate_coverage()

        self.assertEqual(
            counts,
            {
                "platform-bootstrap-local": 2,
                "order-platform-local": 2,
                "observability-local": 6,
            },
        )

    # AppProject security tests.

    def test_n01_permissive_default_repository(self):
        self.project("default")["spec"]["sourceRepos"] = ["*"]
        self.reject_project()

    def test_n02_wildcard_destination(self):
        self.project("order-platform")["spec"]["destinations"] = [
            {"server": "*", "namespace": "*"}
        ]
        self.reject_project()

    def test_n03_wildcard_cluster_resource_permission(self):
        self.project("platform-bootstrap")["spec"][
            "clusterResourceWhitelist"
        ].append({"group": "*", "kind": "*"})

        self.reject_project()

    def test_n04_unauthorized_namespace_permission(self):
        self.project("platform-bootstrap")["spec"][
            "clusterResourceWhitelist"
        ].append({
            "group": "",
            "kind": "Namespace",
            "name": "kube-system",
        })

        self.reject_project()

    def test_n05_expanded_namespaced_resource_whitelist(self):
        self.project("observability")["spec"][
            "namespaceResourceWhitelist"
        ].append({"group": "", "kind": "Secret"})

        self.reject_project()

    def test_n06_missing_appproject(self):
        self.project_resources.remove(
            self.project("observability")
        )

        self.reject_project("Unexpected AppProject inventory")

    def test_n07_duplicate_appproject(self):
        self.project_resources.append(
            copy.deepcopy(self.project("order-platform"))
        )

        self.reject_project("Duplicate AppProject")

    # Application security tests.

    def test_n08_default_project_assignment(self):
        self.application()["spec"]["project"] = "default"
        self.reject_application()

    def test_n09_unauthorized_source_repository(self):
        self.application()["spec"]["source"]["repoURL"] = (
            "https://unauthorized.example.invalid/repository.git"
        )
        self.reject_application()

    def test_n10_unauthorized_source_path(self):
        self.application()["spec"]["source"]["path"] = (
            "k8s/overlays/local/observability"
        )
        self.reject_application()

    def test_n11_unauthorized_destination_cluster(self):
        self.application()["spec"]["destination"]["server"] = (
            "https://unauthorized.example.invalid"
        )
        self.reject_application()

    def test_n12_unauthorized_destination_namespace(self):
        self.application()["spec"]["destination"]["namespace"] = (
            "kube-system"
        )
        self.reject_application()

    def test_n13_automated_synchronization(self):
        self.application()["spec"]["syncPolicy"]["automated"] = {
            "prune": True,
            "selfHeal": True,
        }
        self.reject_application()

    def safe_automated_policy(self):
        return {
            "enabled": True,
            "prune": False,
            "selfHeal": True,
            "allowEmpty": False,
        }

    def test_observability_safe_automated_sync(self):
        self.application("observability-local")["spec"]["syncPolicy"][
            "automated"
        ] = self.safe_automated_policy()

        self.validated_applications()

    def test_observability_unapproved_automated_options(self):
        for field, value in (
            ("prune", True),
            ("selfHeal", False),
            ("allowEmpty", True),
            ("enabled", False),
        ):
            with self.subTest(field=field):
                policy = self.safe_automated_policy()
                policy[field] = value

                self.application("observability-local")["spec"]["syncPolicy"][
                    "automated"
                ] = policy

                self.reject_application()

    def test_order_platform_automation_not_authorized(self):
        self.application("order-platform-local")["spec"]["syncPolicy"][
            "automated"
        ] = self.safe_automated_policy()

        self.reject_application()

    def test_platform_bootstrap_automation_not_authorized(self):
        self.application("platform-bootstrap-local")["spec"]["syncPolicy"][
            "automated"
        ] = self.safe_automated_policy()

        self.reject_application()

    def test_observability_unsafe_sync_options(self):
        policy = self.application("observability-local")["spec"]["syncPolicy"]

        for option in (
            "Force=true",
            "Replace=true",
            "ServerSideApply=true",
        ):
            with self.subTest(option=option):
                policy["syncOptions"] = [
                    "FailOnSharedResource=true",
                    option,
                ]
                self.reject_application()

        policy["syncOptions"] = []
        self.reject_application()

    def test_n14_force_synchronization(self):
        self.application()["spec"]["syncPolicy"][
            "syncOptions"
        ].append("Force=true")

        self.reject_application()

    def test_n15_replace_synchronization(self):
        self.application()["spec"]["syncPolicy"][
            "syncOptions"
        ].append("Replace=true")

        self.reject_application()

    def test_n16_missing_shared_resource_protection(self):
        self.application()["spec"]["syncPolicy"][
            "syncOptions"
        ] = []

        self.reject_application()

    def test_n17_cascading_deletion_finalizer(self):
        self.application()["metadata"]["finalizers"] = [
            "resources-finalizer.argocd.argoproj.io"
        ]

        self.reject_application("Unexpected metadata")

    # Workload authorization tests.

    def test_n18_unauthorized_resource_kind(self):
        self.overlays["observability"].append(
            workload(
                "apps/v1",
                "StatefulSet",
                "unauthorized-database",
                "observability",
            )
        )

        self.reject_coverage("Resource not authorized")

    def test_n19_unauthorized_cross_namespace_workload(self):
        self.overlays["observability"].append(
            workload(
                "apps/v1",
                "Deployment",
                "unauthorized-observer",
                "order-platform",
            )
        )

        self.reject_coverage(
            "Unexpected cross-namespace resource"
        )

    def test_n20_duplicate_workload_identity(self):
        self.overlays["order-platform"].append(
            copy.deepcopy(
                self.overlays["order-platform"][0]
            )
        )

        self.reject_coverage("Shared resource identity")


if __name__ == "__main__":
    unittest.main(verbosity=2)
