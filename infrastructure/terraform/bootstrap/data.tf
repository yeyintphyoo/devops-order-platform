data "aws_caller_identity" "current" {
  lifecycle {
    postcondition {
      condition     = self.account_id == var.expected_account_id
      error_message = "AWS account identity does not match the authorized account."
    }

    postcondition {
      condition = startswith(
        self.arn,
        "arn:aws:sts::${var.expected_account_id}:assumed-role/"
      )
      error_message = "An assumed-role session is required."
    }
  }
}

data "aws_region" "current" {
  lifecycle {
    postcondition {
      condition     = self.region == var.aws_region
      error_message = "AWS provider region does not match the approved region."
    }
  }
}
