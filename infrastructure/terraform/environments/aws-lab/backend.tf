terraform {
  backend "s3" {
    bucket       = ""
    key          = "environments/aws-lab/terraform.tfstate"
    region       = "eu-north-1"
    encrypt      = true
    use_lockfile = true
  }
}
