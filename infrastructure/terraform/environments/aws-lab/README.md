# AWS Lab Environment

Cost-controlled deployment environment for the DevOps Order Platform.

Initial region: eu-north-1.

Infrastructure provisioning requires explicit plan and cost approval.

## Remote state backend

The AWS Lab root module uses the dedicated S3 state key
`environments/aws-lab/terraform.tfstate`.

The actual bucket name and allowed AWS account ID are provided through
private backend configuration. Credentials are obtained using AWS SSO.

Encryption and native S3 locking are required. CI does not connect to
the remote state bucket and initializes with `-backend=false`.
