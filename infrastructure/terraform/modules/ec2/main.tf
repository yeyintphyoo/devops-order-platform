resource "aws_instance" "node" {
  for_each = var.nodes

  ami           = var.ami_id
  instance_type = each.value.instance_type
  subnet_id     = each.value.subnet_id

  vpc_security_group_ids      = var.security_group_ids
  associate_public_ip_address = true
  iam_instance_profile        = var.iam_instance_profile_name

  monitoring                           = false
  disable_api_termination              = true
  disable_api_stop                     = false
  instance_initiated_shutdown_behavior = "stop"

  credit_specification {
    cpu_credits = "standard"
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
    http_protocol_ipv6          = "disabled"
    instance_metadata_tags      = "disabled"
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = each.value.root_volume_gib
    encrypted             = true
    delete_on_termination = true
    iops                  = 3000
    throughput            = 125

    tags = merge(var.tags, {
      Name     = "${each.key}-root"
      NodeRole = each.value.role
    })
  }

  tags = merge(var.tags, {
    Name     = each.key
    NodeRole = each.value.role
  })

  lifecycle {
    prevent_destroy = true
  }
}
