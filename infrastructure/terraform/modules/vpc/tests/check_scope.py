import pathlib
import re


EXPECTED_FILES = {
    "main.tf",
    "variables.tf",
    "outputs.tf",
    "versions.tf",
}

EXPECTED_RESOURCES = {
    ("aws_vpc", "this"),
    ("aws_internet_gateway", "this"),
    ("aws_subnet", "public"),
    ("aws_subnet", "private"),
    ("aws_route_table", "public"),
    ("aws_route_table", "private"),
    ("aws_route", "public_default"),
    ("aws_route_table_association", "public"),
    ("aws_route_table_association", "private"),
    ("aws_default_security_group", "restricted"),
}


def verify(sources):
    if set(sources) != EXPECTED_FILES:
        raise ValueError("Unexpected Terraform source files")

    source = "\n".join(sources.values())

    resources = re.findall(
        r'^\s*resource\s+"([^"]+)"\s+"([^"]+)"',
        source,
        re.MULTILINE,
    )

    if (
        set(resources) != EXPECTED_RESOURCES
        or len(resources) != len(EXPECTED_RESOURCES)
    ):
        raise ValueError("Unauthorized resource declarations")

    if re.search(
        r"^\s*route\s*(?:\{|=)",
        source,
        re.MULTILINE,
    ):
        raise ValueError("Inline routes are not permitted")

    if re.search(
        r'^\s*(?:module|data|provider)\s+"',
        source,
        re.MULTILINE,
    ):
        raise ValueError("Unexpected module, data or provider block")


def main():
    module = pathlib.Path(__file__).resolve().parents[1]

    paths = list(module.glob("*.tf"))
    paths += list(module.glob("*.tf.json"))

    sources = {
        path.name: path.read_text()
        for path in paths
    }

    verify(sources)
    print("[PASS] Exact authorized VPC resource scope")

    mutations = [
        ("NAT gateway", 'resource "aws_nat_gateway" "unsafe" {}'),
        ("Elastic IP", 'resource "aws_eip" "unsafe" {}'),
        ("VPC endpoint", 'resource "aws_vpc_endpoint" "unsafe" {}'),
        ("Additional route", 'resource "aws_route" "unsafe" {}'),
        ("Inline route", "route {}"),
        ("Unexpected module", 'module "unsafe" {}'),
    ]

    for name, mutation in mutations:
        changed = dict(sources)
        changed["main.tf"] += "\n" + mutation + "\n"

        try:
            verify(changed)
        except ValueError:
            print(f"[PASS] Rejected: {name}")
        else:
            raise AssertionError(f"Unsafe mutation accepted: {name}")

    changed = dict(sources)
    changed["override.tf.json"] = "{}"

    try:
        verify(changed)
    except ValueError:
        print("[PASS] Rejected: unexpected override file")
    else:
        raise AssertionError("Unexpected override accepted")

    print("[PASS] Network scope negative mutations: 7/7")


if __name__ == "__main__":
    main()
