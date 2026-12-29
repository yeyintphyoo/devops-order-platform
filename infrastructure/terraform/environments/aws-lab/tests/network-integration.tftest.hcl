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
}

variables {
  expected_account_id = "111122223333"
}

run "authorized_network_integration" {
  command = plan

  assert {
    condition = (
      output.account_verified &&
      output.role_verified &&
      output.region_verified
    )
    error_message = "Existing identity safeguards must remain effective."
  }

  assert {
    condition     = output.network_vpc_cidr == "10.60.0.0/16"
    error_message = "The environment must select the approved VPC CIDR."
  }

  assert {
    condition = (
      output.network_public_subnet_cidrs["a"] == "10.60.0.0/24" &&
      output.network_public_subnet_cidrs["b"] == "10.60.1.0/24" &&
      output.network_private_subnet_cidrs["a"] == "10.60.16.0/20" &&
      output.network_private_subnet_cidrs["b"] == "10.60.32.0/20"
    )
    error_message = "The environment must implement the exact approved subnet design."
  }
}
