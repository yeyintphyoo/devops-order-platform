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

  mock_resource "aws_s3_bucket" {
    defaults = {
      id  = "devops-order-platform-ansible-transfer-abcdefgh"
      arn = "arn:aws:s3:::devops-order-platform-ansible-transfer-abcdefgh"
    }
  }
}

variables {
  expected_account_id = "111122223333"
}

run "transfer_disabled_by_default" {
  command = plan

  assert {
    condition = (
      output.ansible_transfer_enabled == false &&
      output.ansible_transfer_bucket_name == null &&
      output.ansible_transfer_bucket_arn == null &&
      length(module.ansible_transfer) == 0
    )
    error_message = "The transfer bucket must remain disabled by default."
  }
}

run "authorized_transfer_activation" {
  command = plan

  variables {
    enable_ansible_transfer      = true
    ansible_transfer_bucket_name = "devops-order-platform-ansible-transfer-abcdefgh"
  }

  assert {
    condition = (
      output.ansible_transfer_enabled &&
      length(module.ansible_transfer) == 1 &&
      output.ansible_transfer_bucket_name == var.ansible_transfer_bucket_name &&
      output.ansible_transfer_bucket_arn == "arn:aws:s3:::${var.ansible_transfer_bucket_name}"
    )
    error_message = "Only the authorized transfer bucket may be activated."
  }
}

run "reject_enabled_without_bucket_name" {
  command = plan

  variables {
    enable_ansible_transfer = true
  }

  expect_failures = [var.ansible_transfer_bucket_name]
}

run "reject_disabled_with_bucket_name" {
  command = plan

  variables {
    ansible_transfer_bucket_name = "devops-order-platform-ansible-transfer-abcdefgh"
  }

  expect_failures = [var.ansible_transfer_bucket_name]
}

run "reject_state_bucket_reuse" {
  command = plan

  variables {
    enable_ansible_transfer      = true
    ansible_transfer_bucket_name = "devops-order-platform-tfstate-abcdefgh"
  }

  expect_failures = [var.ansible_transfer_bucket_name]
}
