from collections import Counter
from pathlib import Path
import re
import shutil
import tempfile


class PolicyError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise PolicyError(message)


def tokens(text):
    pattern = (
        r'"(?:\\.|[^"\\])*"'
        r'|/\*[\s\S]*?\*/'
        r'|//[^\n]*'
        r'|#[^\n]*'
        r'|[A-Za-z_][A-Za-z0-9_-]*'
        r'|[0-9]+(?:\.[0-9]+)?'
        r'|[^\s]'
    )
    return [
        token for token in re.findall(pattern, text)
        if not token.startswith(("//", "#", "/*"))
    ]


def blocks(path):
    items = tokens(path.read_text())
    result = []
    index = 0

    while index < len(items):
        header = []

        while index < len(items) and items[index] != "{":
            header.append(items[index].strip('"'))
            index += 1

        require(index < len(items), "Invalid block header")

        index += 1
        start = index
        depth = 1

        while index < len(items) and depth:
            if items[index] == "{":
                depth += 1
            elif items[index] == "}":
                depth -= 1
            index += 1

        require(depth == 0, "Unclosed configuration block")
        result.append((tuple(header), items[start:index - 1]))

    return result


def directory_blocks(directory):
    return [
        item
        for path in sorted(directory.glob("*.tf"))
        for item in blocks(path)
    ]


def get_block(items, *key):
    matches = [body for name, body in items if name == key]
    require(len(matches) == 1, f"Missing or duplicate block: {key}")
    return matches[0]


def need(body, snippet):
    expected = tokens(snippet)
    require(
        any(
            body[i:i + len(expected)] == expected
            for i in range(len(body) - len(expected) + 1)
        ),
        f"Required configuration missing: {snippet}",
    )


def forbid(body, *attributes):
    for attribute in attributes:
        require(
            attribute not in body,
            f"Forbidden attribute: {attribute}",
        )


def verify(root):
    ec2 = directory_blocks(root / "modules/ec2")
    access = directory_blocks(root / "modules/ec2-access")
    lab = directory_blocks(root / "environments/aws-lab")

    expected_resources = [
        ("resource", "aws_instance", "node"),
        ("resource", "aws_iam_role", "ssm"),
        ("resource", "aws_iam_role_policy_attachment", "ssm"),
        ("resource", "aws_iam_instance_profile", "ssm"),
        ("resource", "aws_security_group", "nodes"),
        ("resource", "aws_vpc_security_group_ingress_rule", "node_internal"),
        ("resource", "aws_vpc_security_group_egress_rule", "node_internal"),
        ("resource", "aws_vpc_security_group_egress_rule", "https"),
        ("resource", "aws_vpc_security_group_egress_rule", "http"),
    ]

    actual_resources = [
        name for name, _ in ec2 + access + lab
        if name[0] == "resource"
    ]

    require(
        Counter(actual_resources) == Counter(expected_resources),
        "Unexpected compute resource scope",
    )

    node = get_block(ec2, "resource", "aws_instance", "node")

    for snippet in (
        "for_each = var.nodes",
        "ami = var.ami_id",
        "instance_type = each.value.instance_type",
        "subnet_id = each.value.subnet_id",
        "vpc_security_group_ids = var.security_group_ids",
        "iam_instance_profile = var.iam_instance_profile_name",
        "associate_public_ip_address = true",
        "monitoring = false",
        "disable_api_termination = true",
        "disable_api_stop = false",
        'instance_initiated_shutdown_behavior = "stop"',
        'cpu_credits = "standard"',
        'volume_type = "gp3"',
        "volume_size = each.value.root_volume_gib",
        "encrypted = true",
        "delete_on_termination = true",
        "iops = 3000",
        "throughput = 125",
        'http_tokens = "required"',
        'http_endpoint = "enabled"',
        'http_protocol_ipv6 = "disabled"',
        "http_put_response_hop_limit = 1",
        'instance_metadata_tags = "disabled"',
        "lifecycle { prevent_destroy = true }",
    ):
        need(node, snippet)

    forbid(
        node,
        "key_name",
        "user_data",
        "user_data_base64",
        "ebs_block_device",
        "launch_template",
        "instance_market_options",
    )

    role = get_block(access, "resource", "aws_iam_role", "ssm")

    need(role, '''
        assume_role_policy = jsonencode({
          Version = "2012-10-17"
          Statement = [{
            Effect = "Allow"
            Action = "sts:AssumeRole"
            Principal = {
              Service = "ec2.amazonaws.com"
            }
          }]
        })
    ''')

    forbid(role, "inline_policy", "managed_policy_arns")

    attachment = get_block(
        access, "resource", "aws_iam_role_policy_attachment", "ssm"
    )

    need(
        attachment,
        'policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"',
    )
    need(attachment, "role = aws_iam_role.ssm.name")

    profile = get_block(
        access, "resource", "aws_iam_instance_profile", "ssm"
    )
    need(profile, "role = aws_iam_role.ssm.name")

    group = get_block(access, "resource", "aws_security_group", "nodes")

    need(group, "vpc_id = var.vpc_id")
    forbid(group, "ingress", "egress")

    for direction in ("ingress", "egress"):
        peer = get_block(
            access,
            "resource",
            f"aws_vpc_security_group_{direction}_rule",
            "node_internal",
        )

        need(peer, "security_group_id = aws_security_group.nodes.id")
        need(
            peer,
            "referenced_security_group_id = aws_security_group.nodes.id",
        )
        need(peer, 'ip_protocol = "-1"')
        forbid(peer, "cidr_ipv4", "cidr_ipv6", "prefix_list_id")

    for name, port in (("http", 80), ("https", 443)):
        rule = get_block(
            access, "resource", "aws_vpc_security_group_egress_rule", name
        )

        need(rule, "security_group_id = aws_security_group.nodes.id")
        need(rule, 'cidr_ipv4 = "0.0.0.0/0"')
        need(rule, 'ip_protocol = "tcp"')
        need(rule, f"from_port = {port}")
        need(rule, f"to_port = {port}")

        forbid(rule, "cidr_ipv6", "prefix_list_id",
               "referenced_security_group_id")

    activation = get_block(lab, "variable", "enable_ec2")
    need(activation, "default = false")
    need(activation, "type = bool")

    require(
        Counter(name for name, _ in lab if name[0] == "module")
        == Counter([
            ("module", "network"),
            ("module", "ec2"),
            ("module", "ec2_access"),
            ("module", "ansible_transfer"),
        ]),
        "Unexpected environment module scope",
    )

    transfer = get_block(lab, "module", "ansible_transfer")
    need(transfer, 'source = "../../modules/ssm-transfer"')
    need(transfer, "count = var.enable_ansible_transfer ? 1 : 0")

    transfer_activation = get_block(lab, "variable", "enable_ansible_transfer")
    need(transfer_activation, "default = false")
    need(transfer_activation, "type = bool")

    for name in ("ec2", "ec2_access"):
        module = get_block(lab, "module", name)
        need(module, "count = var.enable_ec2 ? 1 : 0")

    ami = get_block(lab, "data", "aws_ami", "approved_ec2")
    need(ami, "count = var.enable_ec2 ? 1 : 0")
    need(ami, 'owners = ["099720109477"]')
    need(ami, "most_recent = false")
    need(ami, 'name = "image-id" values = [var.ec2_ami_id]')

    compute = get_block(lab, "module", "ec2")

    need(compute, 'source = "../../modules/ec2"')
    need(compute, "nodes = local.ec2_nodes")
    need(compute, "ami_id = data.aws_ami.approved_ec2[0].id")
    need(
        compute,
        "security_group_ids = [module.ec2_access[0].security_group_id]",
    )
    need(
        compute,
        "iam_instance_profile_name = module.ec2_access[0].instance_profile_name",
    )

    compute_file = blocks(root / "environments/aws-lab/compute.tf")
    local = get_block(compute_file, "locals")

    need(local, '''
        ec2_nodes = {
          order-aws-cp01 = {
            role = "control-plane"
            instance_type = "t3.medium"
            subnet_id = module.network.public_subnet_ids["a"]
            root_volume_gib = 20
          }
          order-aws-worker01 = {
            role = "worker"
            instance_type = "t3.large"
            subnet_id = module.network.public_subnet_ids["a"]
            root_volume_gib = 30
          }
          order-aws-worker02 = {
            role = "worker"
            instance_type = "t3.large"
            subnet_id = module.network.public_subnet_ids["b"]
            root_volume_gib = 30
          }
        }
    ''')


def negative_tests(root):
    ec2 = "modules/ec2/main.tf"
    security = "modules/ec2-access/security.tf"
    iam = "modules/ec2-access/iam.tf"
    variables = "environments/aws-lab/compute_variables.tf"
    compute = "environments/aws-lab/compute.tf"
    transfer = "environments/aws-lab/ansible_transfer.tf"
    transfer_variables = "environments/aws-lab/ansible_transfer_variables.tf"

    mutations = [
        ("remove destruction protection", ec2,
         r"prevent_destroy\s*=\s*true", "prevent_destroy = false"),
        ("remove termination protection", ec2,
         r"disable_api_termination\s*=\s*true",
         "disable_api_termination = false"),
        ("enable unlimited CPU credits", ec2,
         r'cpu_credits\s*=\s*"standard"', 'cpu_credits = "unlimited"'),
        ("disable disk encryption", ec2,
         r"encrypted\s*=\s*true", "encrypted = false"),
        ("allow IMDSv1", ec2,
         r'http_tokens\s*=\s*"required"', 'http_tokens = "optional"'),
        ("allow public ingress", security,
         r"referenced_security_group_id\s*=\s*aws_security_group\.nodes\.id",
         'cidr_ipv4 = "0.0.0.0/0"'),
        ("alter HTTPS egress", security,
         r"from_port\s*=\s*443", "from_port = 22"),
        ("grant administrator policy", iam,
         "AmazonSSMManagedInstanceCore", "AdministratorAccess"),
        ("introduce unexpected infrastructure", ec2,
         r"\A", 'resource "aws_eip" "unexpected" {}\n'),
        ("activate compute by default", variables,
         r"default\s*=\s*false", "default = true"),
        ("increase approved worker size", compute,
         r'instance_type\s*=\s*"t3.large"',
         'instance_type = "t3.xlarge"'),
        ("allow dynamic AMI selection", compute,
         r"most_recent\s*=\s*false", "most_recent = true"),
        ("introduce unauthorized environment module", transfer,
         r"\Z", '\nmodule "unexpected" {\n  source = "../../modules/ec2"\n}\n'),
        ("alter approved transfer module source", transfer,
         r'source\s*=\s*"\.\./\.\./modules/ssm-transfer"',
         'source = "../../modules/ec2"'),
        ("bypass transfer activation gate", transfer,
         r"count\s*=\s*var\.enable_ansible_transfer\s*\?\s*1\s*:\s*0",
         "count = 1"),
        ("activate transfer bucket by default", transfer_variables,
         r"default\s*=\s*false", "default = true"),
    ]

    for name, relative, pattern, replacement in mutations:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)

            for folder in (
                "modules/ec2",
                "modules/ec2-access",
                "environments/aws-lab",
            ):
                destination = target / folder
                destination.mkdir(parents=True)

                for source in (root / folder).glob("*.tf"):
                    shutil.copyfile(source, destination / source.name)

            path = target / relative

            changed, count = re.subn(
                pattern, replacement, path.read_text(), count=1
            )

            require(count == 1, f"Mutation not applied: {name}")
            path.write_text(changed)

            try:
                verify(target)
            except PolicyError:
                print(f"[PASS] Rejected: {name}")
            else:
                raise PolicyError(f"Unsafe mutation accepted: {name}")

    print(f"[PASS] Negative mutations: {len(mutations)}/{len(mutations)}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]

    verify(root)
    print("[PASS] Exact compute resource scope")
    print("[PASS] EC2 security and lifecycle safeguards")
    print("[PASS] Dedicated IAM and network boundary")
    print("[PASS] Approved compute activation configuration")

    negative_tests(root)
