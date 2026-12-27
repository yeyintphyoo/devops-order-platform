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

run "authorized_identity" {
  command = plan

  assert {
    condition = (
      output.account_verified &&
      output.role_verified &&
      output.region_verified
    )
    error_message = "Authorized identity must be accepted."
  }
}

run "reject_invalid_account_format" {
  command = plan

  variables {
    expected_account_id = "invalid"
  }

  expect_failures = [var.expected_account_id]
}

run "reject_unauthorized_region" {
  command = plan

  variables {
    aws_region = "us-east-1"
  }

  expect_failures = [var.aws_region]
}

run "reject_account_mismatch" {
  command = plan

  override_data {
    target = data.aws_caller_identity.current

    values = {
      account_id = "444455556666"
      arn        = "arn:aws:sts::444455556666:assumed-role/test-role/test-session"
    }
  }

  expect_failures = [data.aws_caller_identity.current]
}

run "reject_root_identity" {
  command = plan

  override_data {
    target = data.aws_caller_identity.current

    values = {
      account_id = "111122223333"
      arn        = "arn:aws:iam::111122223333:root"
    }
  }

  expect_failures = [data.aws_caller_identity.current]
}

run "reject_iam_user_identity" {
  command = plan

  override_data {
    target = data.aws_caller_identity.current

    values = {
      account_id = "111122223333"
      arn        = "arn:aws:iam::111122223333:user/test-user"
    }
  }

  expect_failures = [data.aws_caller_identity.current]
}

run "reject_provider_region_mismatch" {
  command = plan

  override_data {
    target = data.aws_region.current

    values = {
      region = "us-east-1"
    }
  }

  expect_failures = [data.aws_region.current]
}
