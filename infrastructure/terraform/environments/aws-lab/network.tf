module "network" {
  source = "../../modules/vpc"

  name     = "devops-order-platform-lab"
  vpc_cidr = "10.60.0.0/16"

  availability_zones = {
    a = {
      availability_zone_id  = "eun1-az1"
      public_subnet_number  = 0
      private_subnet_number = 1
    }
    b = {
      availability_zone_id  = "eun1-az2"
      public_subnet_number  = 1
      private_subnet_number = 2
    }
  }

  tags = {
    Project     = "devops-order-platform"
    Environment = "aws-lab"
    ManagedBy   = "Terraform"
    Component   = "network"
  }

  depends_on = [
    data.aws_caller_identity.current,
    data.aws_region.current
  ]
}
