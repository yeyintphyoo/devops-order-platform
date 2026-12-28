"""Verify the approved partial S3 backend configuration."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

BACKENDS = {
    "bootstrap/backend.tf": "bootstrap/terraform.tfstate",
    "environments/aws-lab/backend.tf": (
        "environments/aws-lab/terraform.tfstate"
    ),
}


def expected_configuration(key):
    return (
        'terraform {\n'
        '  backend "s3" {\n'
        '    bucket       = ""\n'
        f'    key          = "{key}"\n'
        '    region       = "eu-north-1"\n'
        '    encrypt      = true\n'
        '    use_lockfile = true\n'
        '  }\n'
        '}\n'
    )


def verify(source, key):
    if source != expected_configuration(key):
        raise ValueError("Unapproved backend configuration")


def expect_rejection(source, key):
    try:
        verify(source, key)
    except ValueError:
        return

    raise RuntimeError("Unsafe backend configuration accepted")


def main():
    validated = 0
    rejected = 0

    for relative_path, key in BACKENDS.items():
        source = (ROOT / relative_path).read_text()

        verify(source, key)
        validated += 1

        print(f"[PASS] Exact approved backend: {relative_path}")

        mutations = [
            source.replace("use_lockfile = true", "use_lockfile = false"),
            source.replace("encrypt      = true", "encrypt      = false"),
            source.replace(key, "unapproved/terraform.tfstate"),
            source.replace(
                'bucket       = ""',
                'bucket       = "unapproved-bucket"',
            ),
        ]

        for mutation in mutations:
            if mutation == source:
                raise RuntimeError("Mutation was not generated")

            expect_rejection(mutation, key)
            rejected += 1

    print(f"[PASS] Backend configurations: {validated}/2")
    print(f"[PASS] Unsafe backend mutations rejected: {rejected}/8")


if __name__ == "__main__":
    main()
