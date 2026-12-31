locals {
  ec2_tags = {
    Project     = "devops-order-platform"
    Environment = "aws-lab"
    ManagedBy   = "Terraform"
    Component   = "kubernetes"
    CostCenter  = "personal-lab"
  }

  ec2_nodes = {
    order-aws-cp01 = {
      role            = "control-plane"
      instance_type   = "t3.medium"
      subnet_id       = module.network.public_subnet_ids["a"]
      root_volume_gib = 20
    }

    order-aws-worker01 = {
      role            = "worker"
      instance_type   = "t3.large"
      subnet_id       = module.network.public_subnet_ids["a"]
      root_volume_gib = 30
    }

    order-aws-worker02 = {
      role            = "worker"
      instance_type   = "t3.large"
      subnet_id       = module.network.public_subnet_ids["b"]
      root_volume_gib = 30
    }
  }
}

data "aws_ami" "approved_ec2" {
  count = var.enable_ec2 ? 1 : 0

  owners      = ["099720109477"]
  most_recent = false

  filter {
    name   = "image-id"
    values = [var.ec2_ami_id]
  }

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }

  filter {
    name   = "state"
    values = ["available"]
  }

  filter {
    name   = "root-device-type"
    values = ["ebs"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  depends_on = [
    data.aws_caller_identity.current,
    data.aws_region.current
  ]
}

module "ec2_access" {
  count  = var.enable_ec2 ? 1 : 0
  source = "../../modules/ec2-access"

  name_prefix = "devops-order-platform-lab"
  vpc_id      = module.network.vpc_id
  tags        = local.ec2_tags

  depends_on = [
    data.aws_caller_identity.current,
    data.aws_region.current
  ]
}

module "ec2" {
  count  = var.enable_ec2 ? 1 : 0
  source = "../../modules/ec2"

  ami_id                    = data.aws_ami.approved_ec2[0].id
  nodes                     = local.ec2_nodes
  security_group_ids        = [module.ec2_access[0].security_group_id]
  iam_instance_profile_name = module.ec2_access[0].instance_profile_name
  tags                      = local.ec2_tags

  depends_on = [
    data.aws_caller_identity.current,
    data.aws_region.current
  ]
}
