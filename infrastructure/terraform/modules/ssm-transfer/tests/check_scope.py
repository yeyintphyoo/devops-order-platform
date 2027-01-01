import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

EXPECTED_RESOURCES = {
    ("aws_s3_bucket", "this"),
    ("aws_s3_bucket_ownership_controls", "this"),
    ("aws_s3_bucket_public_access_block", "this"),
    ("aws_s3_bucket_server_side_encryption_configuration", "this"),
    ("aws_s3_bucket_policy", "this"),
    ("aws_s3_bucket_lifecycle_configuration", "this"),
}

RESOURCE_PATTERN = re.compile(
    r'^resource\s+"([^"]+)"\s+"([^"]+)"\s*\{\n(.*?)^\}',
    re.MULTILINE | re.DOTALL,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def assignment(text, key, value):
    return bool(re.search(
        rf"^\s*{re.escape(key)}\s*=\s*{re.escape(value)}\s*$",
        text,
        re.MULTILINE,
    ))


def read_sources():
    sources = {}

    module = ROOT / "modules" / "ssm-transfer"
    environment = ROOT / "environments" / "aws-lab"

    for path in module.iterdir():
        if path.is_file() and path.name.endswith((".tf", ".tf.json")):
            sources[f"module/{path.name}"] = path.read_text()

    for path in environment.glob("ansible_transfer*.tf*"):
        if path.is_file():
            sources[f"environment/{path.name}"] = path.read_text()

    return sources


def check(sources):
    expected_files = {
        "module/main.tf",
        "module/variables.tf",
        "module/outputs.tf",
        "module/versions.tf",
        "environment/ansible_transfer.tf",
        "environment/ansible_transfer_variables.tf",
        "environment/ansible_transfer_outputs.tf",
    }

    require(set(sources) == expected_files, "Unexpected Terraform files")

    main = sources["module/main.tf"]
    matches = RESOURCE_PATTERN.findall(main)

    require(
        len(matches) == 6 and
        {(kind, name) for kind, name, _ in matches} == EXPECTED_RESOURCES,
        "Unexpected resource scope",
    )

    require(
        not RESOURCE_PATTERN.sub("", main).strip(),
        "Unexpected declarations in main.tf",
    )

    for name, text in sources.items():
        if name.startswith("module/") and name != "module/main.tf":
            require(
                not re.search(
                    r'^\s*(resource|data|module|provider|import|moved|removed|ephemeral)\s+(?:"|\{)',
                    text,
                    re.MULTILINE,
                ),
                f"Unexpected declaration in {name}",
            )

    resources = {
        (kind, name): body for kind, name, body in matches
    }

    for address, body in resources.items():
        require(
            re.search(
                r"^  lifecycle \{\n    prevent_destroy\s*=\s*true\n  \}$",
                body,
                re.MULTILINE,
            ),
            f"Missing lifecycle protection: {address}",
        )

    bucket = resources[("aws_s3_bucket", "this")]

    require(
        assignment(bucket, "force_destroy", "false"),
        "Forced destruction must be disabled",
    )

    require(
        assignment(bucket, "object_lock_enabled", "false"),
        "Object Lock must be disabled",
    )

    require(
        not re.search(
            r"^\s*(versioning|acl|object_lock_configuration)\s*(\{|=)",
            bucket,
            re.MULTILINE,
        ),
        "Unexpected inline bucket configuration",
    )

    cleanup = resources[("aws_s3_bucket_lifecycle_configuration", "this")]

    require(
        re.search(r"^    filter \{\}$", cleanup, re.MULTILINE),
        "Lifecycle must cover all objects",
    )

    require(
        re.search(
            r"^    expiration \{\n      days\s*=\s*1\n    \}$",
            cleanup,
            re.MULTILINE,
        ),
        "One-day expiration required",
    )

    require(
        re.search(
            r"^    abort_incomplete_multipart_upload \{\n"
            r"      days_after_initiation\s*=\s*1\n    \}$",
            cleanup,
            re.MULTILINE,
        ),
        "Multipart cleanup required",
    )

    integration = sources["environment/ansible_transfer.tf"]

    require(
        re.fullmatch(
            r'module "ansible_transfer" \{\n.*\n\}\s*',
            integration,
            re.DOTALL,
        ),
        "Unexpected environment module declarations",
    )

    require(
        assignment(integration, "source", '"../../modules/ssm-transfer"'),
        "Unexpected module source",
    )

    require(
        assignment(
            integration,
            "count",
            "var.enable_ansible_transfer ? 1 : 0",
        ),
        "Explicit activation gate required",
    )

    require(
        assignment(
            integration,
            "bucket_name",
            "var.ansible_transfer_bucket_name",
        ),
        "Explicit bucket name required",
    )

    require(
        re.search(
            r"depends_on\s*=\s*\[\s*"
            r"data\.aws_caller_identity\.current,\s*"
            r"data\.aws_region\.current\s*\]",
            integration,
        ),
        "AWS account and region safeguards required",
    )

    variables = sources["environment/ansible_transfer_variables.tf"]

    activation = re.search(
        r'variable "enable_ansible_transfer" \{\n(.*?)^\}',
        variables,
        re.MULTILINE | re.DOTALL,
    )

    require(activation is not None, "Missing activation variable")

    require(
        assignment(activation.group(1), "default", "false"),
        "Transfer activation must default to false",
    )


def reject_mutations(sources):
    count = 0

    def reject(label, modified):
        nonlocal count

        try:
            check(modified)
        except ValueError:
            count += 1
            print(f"[PASS] Rejected mutation: {label}")
            return

        raise RuntimeError(f"Unsafe mutation accepted: {label}")

    main_key = "module/main.tf"
    main = sources[main_key]

    lifecycle_matches = list(re.finditer(
        r"prevent_destroy\s*=\s*true", main
    ))

    require(len(lifecycle_matches) == 6, "Expected six lifecycle safeguards")

    for index, match in enumerate(lifecycle_matches, 1):
        modified = dict(sources)
        modified[main_key] = (
            main[:match.start()] +
            "prevent_destroy = false" +
            main[match.end():]
        )
        reject(f"removed lifecycle protection {index}", modified)

    for label, pattern, replacement in [
        ("forced deletion", r"force_destroy\s*=\s*false",
         "force_destroy = true"),
        ("object lock", r"object_lock_enabled\s*=\s*false",
         "object_lock_enabled = true"),
        ("restricted cleanup scope", r"filter \{\}",
         'filter { prefix = "selected/" }'),
        ("longer expiration", r"\bdays\s*=\s*1\b",
         "days = 7"),
        ("longer multipart retention", r"days_after_initiation\s*=\s*1",
         "days_after_initiation = 7"),
    ]:
        modified = dict(sources)
        modified[main_key], replacements = re.subn(
            pattern, replacement, main, count=1
        )

        require(replacements == 1, f"Mutation target missing: {label}")
        reject(label, modified)

    for resource_type in [
        "aws_s3_bucket_versioning",
        "aws_iam_role",
        "aws_nat_gateway",
    ]:
        modified = dict(sources)
        modified[main_key] += (
            f'\nresource "{resource_type}" "unexpected" {{\n}}\n'
        )
        reject(resource_type, modified)

    modified = dict(sources)
    modified["module/extra.tf.json"] = "{}"
    reject("unexpected JSON Terraform configuration", modified)

    integration_key = "environment/ansible_transfer.tf"
    modified = dict(sources)

    modified[integration_key] = sources[integration_key].replace(
        "var.enable_ansible_transfer ? 1 : 0", "1"
    )

    reject("bypassed activation gate", modified)

    variables_key = "environment/ansible_transfer_variables.tf"
    modified = dict(sources)

    modified[variables_key] = re.sub(
        r"default\s*=\s*false",
        "default = true",
        sources[variables_key],
        count=1,
    )

    reject("enabled by default", modified)

    return count


if __name__ == "__main__":
    sources = read_sources()
    check(sources)

    print("[PASS] Exact six managed resource declarations")
    print("[PASS] All six prevent_destroy protections")
    print("[PASS] No versioning, IAM or network resources")
    print("[PASS] Explicit activation and cleanup safeguards")

    count = reject_mutations(sources)

    print(f"[PASS] Negative security mutations: {count}/{count}")
