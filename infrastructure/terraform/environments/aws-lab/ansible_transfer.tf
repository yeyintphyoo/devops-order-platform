module "ansible_transfer" {
  source = "../../modules/ssm-transfer"
  count  = var.enable_ansible_transfer ? 1 : 0

  bucket_name = var.ansible_transfer_bucket_name

  tags = {
    Name      = var.ansible_transfer_bucket_name
    Component = "ansible-transfer"
  }

  depends_on = [
    data.aws_caller_identity.current,
    data.aws_region.current
  ]
}
