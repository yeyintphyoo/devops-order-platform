output "instance_profile_name" {
  description = "Dedicated Systems Manager instance profile."
  value       = aws_iam_instance_profile.ssm.name

  depends_on = [
    aws_iam_role_policy_attachment.ssm
  ]
}

output "role_name" {
  description = "Dedicated EC2 Systems Manager role."
  value       = aws_iam_role.ssm.name
}

output "security_group_id" {
  description = "Dedicated Kubernetes node security group."
  value       = aws_security_group.nodes.id

  depends_on = [
    aws_vpc_security_group_ingress_rule.node_internal,
    aws_vpc_security_group_egress_rule.node_internal,
    aws_vpc_security_group_egress_rule.https,
    aws_vpc_security_group_egress_rule.http
  ]
}
