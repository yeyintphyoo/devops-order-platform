mock_provider "aws" {
  override_during = apply

  mock_resource "aws_security_group" {
    defaults = {
      id = "sg-0123456789abcdef0"
    }
  }
}

variables {
  name_prefix = "order-platform-test"
  vpc_id      = "vpc-0123456789abcdef0"
}

run "approved_access_configuration" {
  command = apply

  assert {
    condition = (
      length(jsondecode(aws_iam_role.ssm.assume_role_policy).Statement) == 1 &&
      jsondecode(aws_iam_role.ssm.assume_role_policy).Statement[0].Effect == "Allow" &&
      jsondecode(aws_iam_role.ssm.assume_role_policy).Statement[0].Action == "sts:AssumeRole" &&
      jsondecode(aws_iam_role.ssm.assume_role_policy).Statement[0].Principal.Service == "ec2.amazonaws.com"
    )

    error_message = "Only EC2 may assume the SSM role."
  }

  assert {
    condition = (
      aws_iam_role_policy_attachment.ssm.policy_arn ==
      "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore" &&
      aws_iam_role_policy_attachment.ssm.role == aws_iam_role.ssm.name &&
      aws_iam_instance_profile.ssm.role == aws_iam_role.ssm.name
    )

    error_message = "Incorrect SSM policy or instance profile binding."
  }

  assert {
    condition = (
      aws_security_group.nodes.vpc_id == var.vpc_id &&
      aws_vpc_security_group_ingress_rule.node_internal.security_group_id ==
      aws_security_group.nodes.id &&
      aws_vpc_security_group_ingress_rule.node_internal.referenced_security_group_id ==
      aws_security_group.nodes.id &&
      aws_vpc_security_group_ingress_rule.node_internal.ip_protocol == "-1"
    )

    error_message = "Private node ingress boundary violated."
  }

  assert {
    condition = (
      aws_vpc_security_group_egress_rule.node_internal.security_group_id ==
      aws_security_group.nodes.id &&
      aws_vpc_security_group_egress_rule.node_internal.referenced_security_group_id ==
      aws_security_group.nodes.id &&
      aws_vpc_security_group_egress_rule.node_internal.ip_protocol == "-1"
    )

    error_message = "Private node egress boundary violated."
  }

  assert {
    condition = (
      aws_vpc_security_group_egress_rule.https.cidr_ipv4 == "0.0.0.0/0" &&
      aws_vpc_security_group_egress_rule.https.ip_protocol == "tcp" &&
      aws_vpc_security_group_egress_rule.https.from_port == 443 &&
      aws_vpc_security_group_egress_rule.https.to_port == 443 &&
      aws_vpc_security_group_egress_rule.http.cidr_ipv4 == "0.0.0.0/0" &&
      aws_vpc_security_group_egress_rule.http.ip_protocol == "tcp" &&
      aws_vpc_security_group_egress_rule.http.from_port == 80 &&
      aws_vpc_security_group_egress_rule.http.to_port == 80
    )

    error_message = "Approved HTTP and HTTPS egress must be preserved."
  }
}

run "reject_invalid_vpc" {
  command = plan

  variables {
    vpc_id = "invalid-vpc"
  }

  expect_failures = [var.vpc_id]
}

run "reject_invalid_name" {
  command = plan

  variables {
    name_prefix = "INVALID NAME"
  }

  expect_failures = [var.name_prefix]
}
