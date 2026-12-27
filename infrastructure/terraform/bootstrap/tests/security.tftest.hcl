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
      arn = "arn:aws:s3:::devops-order-platform-tfstate-0123456789abcdef"
    }
  }
}

variables {
  expected_account_id = "111122223333"
  state_bucket_name   = "devops-order-platform-tfstate-0123456789abcdef"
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

run "reject_wrong_bucket_prefix" {
  command = plan

  variables {
    state_bucket_name = "unapproved-tfstate-0123456789abcdef"
  }

  expect_failures = [var.state_bucket_name]
}

run "reject_short_bucket_suffix" {
  command = plan

  variables {
    state_bucket_name = "devops-order-platform-tfstate-1234"
  }

  expect_failures = [var.state_bucket_name]
}

run "reject_uppercase_bucket_suffix" {
  command = plan

  variables {
    state_bucket_name = "devops-order-platform-tfstate-0123456789ABCDEF"
  }

  expect_failures = [var.state_bucket_name]
}

run "secure_s3_configuration" {
  command = plan

  assert {
    condition = (
      aws_s3_bucket.state.bucket == var.state_bucket_name &&
      output.state_bucket_name == var.state_bucket_name &&
      aws_s3_bucket.state.force_destroy == false
    )
    error_message = "Bucket naming or destruction safeguards failed."
  }

  assert {
    condition = (
      aws_s3_bucket_public_access_block.state.block_public_acls &&
      aws_s3_bucket_public_access_block.state.block_public_policy &&
      aws_s3_bucket_public_access_block.state.ignore_public_acls &&
      aws_s3_bucket_public_access_block.state.restrict_public_buckets
    )
    error_message = "All four public access protections must be enabled."
  }

  assert {
    condition = (
      one(aws_s3_bucket_ownership_controls.state.rule).object_ownership
      == "BucketOwnerEnforced"
    )
    error_message = "Bucket ownership must disable ACL-based access."
  }

  assert {
    condition = (
      one(aws_s3_bucket_versioning.state.versioning_configuration).status
      == "Enabled"
    )
    error_message = "State versioning must be enabled."
  }

  assert {
    condition = (
      one(
        one(
          aws_s3_bucket_server_side_encryption_configuration.state.rule
        ).apply_server_side_encryption_by_default
      ).sse_algorithm == "AES256"
    )
    error_message = "SSE-S3 AES256 encryption is required."
  }

  assert {
    condition = (
      aws_s3_bucket_public_access_block.state.bucket == aws_s3_bucket.state.id &&
      aws_s3_bucket_ownership_controls.state.bucket == aws_s3_bucket.state.id &&
      aws_s3_bucket_versioning.state.bucket == aws_s3_bucket.state.id &&
      aws_s3_bucket_server_side_encryption_configuration.state.bucket == aws_s3_bucket.state.id &&
      aws_s3_bucket_policy.state.bucket == aws_s3_bucket.state.id
    )
    error_message = "Every security configuration must reference the approved state bucket."
  }

  assert {
    condition = jsonencode(
      jsondecode(aws_s3_bucket_policy.state.policy)
      ) == jsonencode({
        Version = "2012-10-17"
        Statement = [
          {
            Sid       = "DenyInsecureTransport"
            Effect    = "Deny"
            Principal = "*"
            Action    = "s3:*"
            Resource = [
              aws_s3_bucket.state.arn,
              "${aws_s3_bucket.state.arn}/*"
            ]
            Condition = {
              Bool = {
                "aws:SecureTransport" = "false"
              }
            }
          }
        ]
    })
    error_message = "The bucket policy must deny insecure transport without granting additional access."
  }
}
