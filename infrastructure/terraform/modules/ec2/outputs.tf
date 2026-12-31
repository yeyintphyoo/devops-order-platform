output "nodes" {
  description = "EC2 identities and private Kubernetes connectivity."

  value = {
    for name, node in aws_instance.node :
    name => {
      instance_id       = node.id
      instance_type     = node.instance_type
      private_ip        = node.private_ip
      availability_zone = node.availability_zone
      subnet_id         = node.subnet_id
      role              = var.nodes[name].role
    }
  }
}

output "instance_ids" {
  description = "EC2 instance IDs for controlled operations."

  value = {
    for name, node in aws_instance.node :
    name => node.id
  }
}
