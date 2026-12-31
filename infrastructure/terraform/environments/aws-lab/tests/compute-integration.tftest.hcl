mock_provider "aws" {
  override_during = plan

  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "111122223333"
      arn        = "arn:aws:sts::111122223333:assumed-role/test-role/test-session"
    }
  }

  mock_data "aws_region" {
    defaults = {
      region = "eu-north-1"
    }
  }

  mock_data "aws_ami" {
    defaults = {
      id = "ami-0123456789abcdef0"
    }
  }

  mock_resource "aws_security_group" {
    defaults = {
      id = "sg-0123456789abcdef0"
    }
  }
}

override_module {
  target          = module.network
  override_during = plan

  outputs = {
    vpc_id   = "vpc-0123456789abcdef0"
    vpc_cidr = "10.60.0.0/16"

    public_subnet_ids = {
      a = "subnet-0123456789abcdef0"
      b = "subnet-0123456789abcdef1"
    }

    private_subnet_ids = {
      a = "subnet-0123456789abcdef2"
      b = "subnet-0123456789abcdef3"
    }

    public_subnet_cidrs = {
      a = "10.60.0.0/24"
      b = "10.60.1.0/24"
    }

    private_subnet_cidrs = {
      a = "10.60.16.0/20"
      b = "10.60.32.0/20"
    }

    public_route_table_id = "rtb-0123456789abcdef0"

    private_route_table_ids = {
      a = "rtb-0123456789abcdef1"
      b = "rtb-0123456789abcdef2"
    }

    internet_gateway_id       = "igw-0123456789abcdef0"
    default_security_group_id = "sg-0123456789abcdef1"
  }
}

variables {
  expected_account_id = "111122223333"
}

run "default_compute_disabled" {
  command = plan

  assert {
    condition = (
      !output.ec2_enabled &&
      length(module.ec2) == 0 &&
      length(module.ec2_access) == 0 &&
      length(data.aws_ami.approved_ec2) == 0 &&
      length(output.ec2_nodes) == 0 &&
      length(output.ec2_instance_ids) == 0
    )

    error_message = "Compute resources must be disabled by default."
  }

  assert {
    condition     = output.network_vpc_cidr == "10.60.0.0/16"
    error_message = "The existing network interface must be preserved."
  }
}

run "approved_compute_activation" {
  command = plan

  variables {
    enable_ec2 = true
    ec2_ami_id = "ami-0123456789abcdef0"
  }

  assert {
    condition = (
      output.ec2_enabled &&
      length(module.ec2) == 1 &&
      length(module.ec2_access) == 1 &&
      length(data.aws_ami.approved_ec2) == 1
    )

    error_message = "Approved compute modules must be activated."
  }

  assert {
    condition = (
      length(local.ec2_nodes) == 3 &&
      local.ec2_nodes["order-aws-cp01"].role == "control-plane" &&
      local.ec2_nodes["order-aws-worker01"].role == "worker" &&
      local.ec2_nodes["order-aws-worker02"].role == "worker"
    )

    error_message = "Exact Kubernetes topology must be preserved."
  }

  assert {
    condition = (
      local.ec2_nodes["order-aws-cp01"].instance_type == "t3.medium" &&
      local.ec2_nodes["order-aws-worker01"].instance_type == "t3.large" &&
      local.ec2_nodes["order-aws-worker02"].instance_type == "t3.large" &&
      sum([
        for node in local.ec2_nodes :
        node.root_volume_gib
      ]) == 80
    )

    error_message = "Approved compute or storage allocation violated."
  }

  assert {
    condition = (
      local.ec2_nodes["order-aws-cp01"].subnet_id ==
      module.network.public_subnet_ids["a"] &&
      local.ec2_nodes["order-aws-worker01"].subnet_id ==
      module.network.public_subnet_ids["a"] &&
      local.ec2_nodes["order-aws-worker02"].subnet_id ==
      module.network.public_subnet_ids["b"]
    )

    error_message = "Approved two-AZ placement violated."
  }

  assert {
    condition = (
      length(output.ec2_nodes) == 3 &&
      output.ec2_nodes["order-aws-cp01"].instance_type == "t3.medium" &&
      output.ec2_nodes["order-aws-worker01"].instance_type == "t3.large" &&
      output.ec2_nodes["order-aws-worker02"].instance_type == "t3.large"
    )

    error_message = "Compute module outputs do not match approved sizing."
  }

  assert {
    condition = (
      data.aws_ami.approved_ec2[0].id == var.ec2_ami_id &&
      data.aws_ami.approved_ec2[0].most_recent == false &&
      toset(data.aws_ami.approved_ec2[0].owners) ==
      toset(["099720109477"])
    )

    error_message = "Approved Canonical AMI pinning must be preserved."
  }
}

run "reject_missing_ami" {
  command = plan

  variables {
    enable_ec2 = true
    ec2_ami_id = null
  }

  expect_failures = [var.ec2_ami_id]
}

run "reject_invalid_ami" {
  command = plan

  variables {
    enable_ec2 = true
    ec2_ami_id = "latest"
  }

  expect_failures = [var.ec2_ami_id]
}
