mock_provider "aws" {
  override_during = plan
}

variables {
  ami_id                    = "ami-0123456789abcdef0"
  security_group_ids        = ["sg-0123456789abcdef0"]
  iam_instance_profile_name = "test-ec2-ssm"

  nodes = {
    cp01 = {
      role            = "control-plane"
      instance_type   = "t3.medium"
      subnet_id       = "subnet-0123456789abcdef0"
      root_volume_gib = 20
    }

    worker01 = {
      role            = "worker"
      instance_type   = "t3.large"
      subnet_id       = "subnet-0123456789abcdef0"
      root_volume_gib = 30
    }

    worker02 = {
      role            = "worker"
      instance_type   = "t3.large"
      subnet_id       = "subnet-0123456789abcdef1"
      root_volume_gib = 30
    }
  }
}

run "approved_three_node_configuration" {
  command = plan

  assert {
    condition     = length(aws_instance.node) == 3
    error_message = "Exactly three nodes expected."
  }

  assert {
    condition = (
      aws_instance.node["cp01"].instance_type == "t3.medium" &&
      aws_instance.node["worker01"].instance_type == "t3.large" &&
      aws_instance.node["worker02"].instance_type == "t3.large"
    )

    error_message = "Approved instance sizing must be preserved."
  }

  assert {
    condition = alltrue([
      for name, node in aws_instance.node :
      node.ami == var.ami_id &&
      node.subnet_id == var.nodes[name].subnet_id &&
      node.iam_instance_profile == var.iam_instance_profile_name &&
      node.vpc_security_group_ids == var.security_group_ids &&
      node.associate_public_ip_address == true
    ])

    error_message = "Incorrect EC2 image, network or IAM configuration."
  }

  assert {
    condition = alltrue([
      for name, node in aws_instance.node :
      one(node.root_block_device).encrypted == true &&
      one(node.root_block_device).volume_type == "gp3" &&
      one(node.root_block_device).volume_size == var.nodes[name].root_volume_gib &&
      one(node.root_block_device).delete_on_termination == true &&
      one(node.root_block_device).iops == 3000 &&
      one(node.root_block_device).throughput == 125
    ])

    error_message = "Root storage security or sizing violated."
  }

  assert {
    condition = alltrue([
      for node in aws_instance.node :
      one(node.metadata_options).http_tokens == "required" &&
      one(node.metadata_options).http_endpoint == "enabled" &&
      one(node.metadata_options).http_put_response_hop_limit == 1 &&
      one(node.metadata_options).instance_metadata_tags == "disabled"
    ])

    error_message = "IMDSv2 metadata protections must be preserved."
  }

  assert {
    condition = alltrue([
      for node in aws_instance.node :
      one(node.credit_specification).cpu_credits == "standard" &&
      node.disable_api_termination == true &&
      node.disable_api_stop == false &&
      node.instance_initiated_shutdown_behavior == "stop" &&
      node.monitoring == false
    ])

    error_message = "Cost or lifecycle safeguards violated."
  }
}

run "reject_invalid_ami" {
  command = plan

  variables {
    ami_id = "latest"
  }

  expect_failures = [var.ami_id]
}

run "reject_empty_node_inventory" {
  command = plan

  variables {
    nodes = {}
  }

  expect_failures = [var.nodes]
}

run "reject_unauthorized_instance_type" {
  command = plan

  variables {
    nodes = {
      invalid = {
        role            = "worker"
        instance_type   = "m5.large"
        subnet_id       = "subnet-0123456789abcdef0"
        root_volume_gib = 30
      }
    }
  }

  expect_failures = [var.nodes]
}

run "reject_invalid_role" {
  command = plan

  variables {
    nodes = {
      invalid = {
        role            = "database"
        instance_type   = "t3.large"
        subnet_id       = "subnet-0123456789abcdef0"
        root_volume_gib = 30
      }
    }
  }

  expect_failures = [var.nodes]
}

run "reject_oversized_root_volume" {
  command = plan

  variables {
    nodes = {
      invalid = {
        role            = "worker"
        instance_type   = "t3.large"
        subnet_id       = "subnet-0123456789abcdef0"
        root_volume_gib = 100
      }
    }
  }

  expect_failures = [var.nodes]
}

run "reject_invalid_subnet" {
  command = plan

  variables {
    nodes = {
      invalid = {
        role            = "worker"
        instance_type   = "t3.large"
        subnet_id       = "invalid-subnet"
        root_volume_gib = 30
      }
    }
  }

  expect_failures = [var.nodes]
}

run "reject_missing_security_group" {
  command = plan

  variables {
    security_group_ids = []
  }

  expect_failures = [var.security_group_ids]
}

run "reject_invalid_security_group" {
  command = plan

  variables {
    security_group_ids = ["invalid-group"]
  }

  expect_failures = [var.security_group_ids]
}

run "reject_missing_instance_profile" {
  command = plan

  variables {
    iam_instance_profile_name = ""
  }

  expect_failures = [var.iam_instance_profile_name]
}
