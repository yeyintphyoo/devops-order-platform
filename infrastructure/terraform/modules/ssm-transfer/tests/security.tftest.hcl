mock_provider "aws" {
  override_during = plan

  mock_resource "aws_s3_bucket" {
    defaults = {
      id  = "devops-order-platform-ansible-transfer-abcdefgh"
      arn = "arn:aws:s3:::devops-order-platform-ansible-transfer-abcdefgh"
    }
  }
}

variables {
  bucket_name = "devops-order-platform-ansible-transfer-abcdefgh"
}

run "approved_transfer_bucket" {
  command = plan

  assert {
    condition = (
      aws_s3_bucket.this.bucket == var.bucket_name &&
      aws_s3_bucket.this.force_destroy == false &&
      aws_s3_bucket.this.object_lock_enabled == false
    )
    error_message = "Bucket identity and destruction safeguards must be preserved."
  }

  assert {
    condition = (
      aws_s3_bucket_public_access_block.this.block_public_acls &&
      aws_s3_bucket_public_access_block.this.block_public_policy &&
      aws_s3_bucket_public_access_block.this.ignore_public_acls &&
      aws_s3_bucket_public_access_block.this.restrict_public_buckets
    )
    error_message = "All four public access protections are required."
  }

  assert {
    condition = (
      one(aws_s3_bucket_ownership_controls.this.rule).object_ownership
      == "BucketOwnerEnforced"
    )
    error_message = "Bucket owner enforced ownership is required."
  }

  assert {
    condition = (
      one(one(aws_s3_bucket_server_side_encryption_configuration.this.rule).apply_server_side_encryption_by_default).sse_algorithm
      == "AES256"
    )
    error_message = "AES256 encryption is required."
  }

  assert {
    condition = (
      length(jsondecode(aws_s3_bucket_policy.this.policy).Statement) == 1 &&
      one(jsondecode(aws_s3_bucket_policy.this.policy).Statement).Effect == "Deny" &&
      one(jsondecode(aws_s3_bucket_policy.this.policy).Statement).Principal == "*" &&
      one(jsondecode(aws_s3_bucket_policy.this.policy).Statement).Action == "s3:*" &&
      one(jsondecode(aws_s3_bucket_policy.this.policy).Statement).Condition.Bool["aws:SecureTransport"] == "false"
    )
    error_message = "The policy must deny insecure transport without granting access."
  }

  assert {
    condition = (
      toset(one(jsondecode(aws_s3_bucket_policy.this.policy).Statement).Resource)
      == toset([
        aws_s3_bucket.this.arn,
        "${aws_s3_bucket.this.arn}/*"
      ])
    )
    error_message = "TLS protection must cover the bucket and its objects."
  }

  assert {
    condition = (
      length(aws_s3_bucket_lifecycle_configuration.this.rule) == 1 &&
      one(aws_s3_bucket_lifecycle_configuration.this.rule).status == "Enabled" &&
      one(one(aws_s3_bucket_lifecycle_configuration.this.rule).expiration).days == 1 &&
      one(one(aws_s3_bucket_lifecycle_configuration.this.rule).abort_incomplete_multipart_upload).days_after_initiation == 1
    )
    error_message = "Temporary storage cleanup must be enabled for one day."
  }

  assert {
    condition = (
      output.bucket_name == var.bucket_name &&
      output.bucket_arn == "arn:aws:s3:::${var.bucket_name}"
    )
    error_message = "Module outputs must identify the approved bucket."
  }
}

run "reject_terraform_state_bucket_name" {
  command = plan

  variables {
    bucket_name = "devops-order-platform-tfstate-abcdefgh"
  }

  expect_failures = [var.bucket_name]
}

run "reject_uppercase_name" {
  command = plan

  variables {
    bucket_name = "devops-order-platform-ansible-transfer-ABCDefgh"
  }

  expect_failures = [var.bucket_name]
}

run "reject_short_suffix" {
  command = plan

  variables {
    bucket_name = "devops-order-platform-ansible-transfer-abc"
  }

  expect_failures = [var.bucket_name]
}

run "reject_oversized_name" {
  command = plan

  variables {
    bucket_name = "devops-order-platform-ansible-transfer-abcdefghijklmnopqrstuvwxyz"
  }

  expect_failures = [var.bucket_name]
}
