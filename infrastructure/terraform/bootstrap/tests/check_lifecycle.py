"""Check lifecycle safeguards in the canonical bootstrap S3 configuration."""

from pathlib import Path
import re


EXPECTED_RESOURCES = {
    "aws_s3_bucket.state",
    "aws_s3_bucket_public_access_block.state",
    "aws_s3_bucket_ownership_controls.state",
    "aws_s3_bucket_versioning.state",
    "aws_s3_bucket_server_side_encryption_configuration.state",
    "aws_s3_bucket_policy.state",
}


def verify(source):
    resources = re.findall(
        r'^resource "([^"]+)" "([^"]+)" \{\n(.*?)^\}',
        source,
        re.MULTILINE | re.DOTALL,
    )

    addresses = {f"{kind}.{name}" for kind, name, _ in resources}

    if len(resources) != 6 or addresses != EXPECTED_RESOURCES:
        raise ValueError("Unexpected bootstrap resource inventory")

    for kind, name, body in resources:
        address = f"{kind}.{name}"

        lifecycle = re.findall(
            r"^  lifecycle \{\n"
            r"    prevent_destroy = true\n"
            r"  \}$",
            body,
            re.MULTILINE,
        )

        if len(lifecycle) != 1:
            raise ValueError(f"Missing lifecycle protection: {address}")

        if address == "aws_s3_bucket.state":
            if not re.search(
                r"^  force_destroy[ \t]*=[ \t]*false$",
                body,
                re.MULTILINE,
            ):
                raise ValueError("Forced bucket deletion must be disabled")


def expect_rejection(source):
    try:
        verify(source)
    except ValueError:
        return

    raise RuntimeError("Unsafe lifecycle mutation was accepted")


def main():
    source_path = Path(__file__).resolve().parents[1] / "s3.tf"
    source = source_path.read_text()

    verify(source)

    for address in sorted(EXPECTED_RESOURCES):
        print(f"[PASS] prevent_destroy: {address}")

    print("[PASS] force_destroy=false")

    matches = list(
        re.finditer(r"^    prevent_destroy = true$", source, re.MULTILINE)
    )

    if len(matches) != 6:
        raise RuntimeError("Unexpected lifecycle protection inventory")

    for index, match in enumerate(matches, start=1):
        mutation = (
            source[:match.start()]
            + "    prevent_destroy = false"
            + source[match.end():]
        )

        expect_rejection(mutation)
        print(f"[PASS] Unsafe lifecycle mutation {index} rejected")

    mutation, count = re.subn(
        r"(^  force_destroy[ \t]*=[ \t]*)false$",
        r"\g<1>true",
        source,
        count=1,
        flags=re.MULTILINE,
    )

    if count != 1:
        raise RuntimeError("Unable to generate force_destroy mutation")

    expect_rejection(mutation)

    print("[PASS] force_destroy=true mutation rejected")
    print("[PASS] Lifecycle protection verification: 6/6")
    print("[PASS] Negative mutation verification: 7/7")


if __name__ == "__main__":
    main()
