resource "aws_security_group" "nodes" {
  name        = "${var.name_prefix}-k8s-nodes"
  description = "Dedicated Kubernetes laboratory node boundary"
  vpc_id      = var.vpc_id

  tags = merge(var.tags, {
    Name = "${var.name_prefix}-k8s-nodes"
  })
}

resource "aws_vpc_security_group_ingress_rule" "node_internal" {
  security_group_id            = aws_security_group.nodes.id
  referenced_security_group_id = aws_security_group.nodes.id

  ip_protocol = "-1"
  description = "Private communication among laboratory nodes"

  tags = var.tags
}

resource "aws_vpc_security_group_egress_rule" "node_internal" {
  security_group_id            = aws_security_group.nodes.id
  referenced_security_group_id = aws_security_group.nodes.id

  ip_protocol = "-1"
  description = "Private communication among laboratory nodes"

  tags = var.tags
}

resource "aws_vpc_security_group_egress_rule" "https" {
  security_group_id = aws_security_group.nodes.id

  cidr_ipv4   = "0.0.0.0/0"
  ip_protocol = "tcp"
  from_port   = 443
  to_port     = 443
  description = "HTTPS for SSM and software downloads"

  tags = var.tags
}

resource "aws_vpc_security_group_egress_rule" "http" {
  security_group_id = aws_security_group.nodes.id

  cidr_ipv4   = "0.0.0.0/0"
  ip_protocol = "tcp"
  from_port   = 80
  to_port     = 80
  description = "HTTP for package repositories"

  tags = var.tags
}
