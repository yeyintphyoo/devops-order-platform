mock_provider "aws" {
  override_during = plan
}

variables {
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
  }
}

run "authorized_network" {
  command = apply

  assert {
    condition = (
      aws_vpc.this.cidr_block == "10.60.0.0/16" &&
      aws_vpc.this.enable_dns_support &&
      aws_vpc.this.enable_dns_hostnames &&
      !aws_vpc.this.assign_generated_ipv6_cidr_block
    )
    error_message = "VPC configuration must match the approved IPv4 network."
  }

  assert {
    condition = (
      length(aws_subnet.public) == 2 &&
      length(aws_subnet.private) == 2 &&
      aws_subnet.public["a"].cidr_block == "10.60.0.0/24" &&
      aws_subnet.public["b"].cidr_block == "10.60.1.0/24" &&
      aws_subnet.private["a"].cidr_block == "10.60.16.0/20" &&
      aws_subnet.private["b"].cidr_block == "10.60.32.0/20"
    )
    error_message = "All four subnet CIDRs must match the authorized design."
  }

  assert {
    condition = alltrue([
      for subnet in concat(
        values(aws_subnet.public),
        values(aws_subnet.private)
      ) :
      !subnet.map_public_ip_on_launch &&
      !subnet.assign_ipv6_address_on_creation
    ])
    error_message = "Automatic public IPv4 and IPv6 assignment must be disabled."
  }

  assert {
    condition = (
      aws_subnet.public["a"].availability_zone_id == "eun1-az1" &&
      aws_subnet.private["a"].availability_zone_id == "eun1-az1" &&
      aws_subnet.public["b"].availability_zone_id == "eun1-az2" &&
      aws_subnet.private["b"].availability_zone_id == "eun1-az2"
    )
    error_message = "Subnet placement must match the two authorized AZs."
  }

  assert {
    condition = (
      aws_route.public_default.destination_cidr_block == "0.0.0.0/0" &&
      aws_route.public_default.gateway_id == aws_internet_gateway.this.id &&
      aws_route.public_default.route_table_id == aws_route_table.public.id
    )
    error_message = "Only the authorized public internet route is permitted."
  }

  assert {
    condition = (
      length(aws_route_table.private) == 2 &&
      length(aws_route_table_association.public) == 2 &&
      length(aws_route_table_association.private) == 2
    )
    error_message = "Explicit subnet routing associations are required."
  }

  assert {
    condition = alltrue([
      for key, association in aws_route_table_association.private :
      association.route_table_id == aws_route_table.private[key].id
    ])
    error_message = "Private subnets must use dedicated private route tables."
  }

  assert {
    condition = (
      length(aws_default_security_group.restricted.ingress) == 0 &&
      length(aws_default_security_group.restricted.egress) == 0 &&
      aws_default_security_group.restricted.vpc_id == aws_vpc.this.id
    )
    error_message = "The new VPC default security group must deny all traffic."
  }
}

run "reject_non_private_vpc" {
  command = plan

  variables {
    vpc_cidr = "8.8.0.0/16"
  }

  expect_failures = [var.vpc_cidr]
}

run "reject_invalid_vpc_prefix" {
  command = plan

  variables {
    vpc_cidr = "10.60.0.0/20"
  }

  expect_failures = [var.vpc_cidr]
}

run "reject_single_az" {
  command = plan

  variables {
    availability_zones = {
      a = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 0
        private_subnet_number = 1
      }
    }
  }

  expect_failures = [var.availability_zones]
}

run "reject_duplicate_az" {
  command = plan

  variables {
    availability_zones = {
      a = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 0
        private_subnet_number = 1
      }
      b = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 1
        private_subnet_number = 2
      }
    }
  }

  expect_failures = [var.availability_zones]
}

run "reject_duplicate_public_subnet" {
  command = plan

  variables {
    availability_zones = {
      a = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 0
        private_subnet_number = 1
      }
      b = {
        availability_zone_id  = "eun1-az2"
        public_subnet_number  = 0
        private_subnet_number = 2
      }
    }
  }

  expect_failures = [var.availability_zones]
}

run "reject_duplicate_private_subnet" {
  command = plan

  variables {
    availability_zones = {
      a = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 0
        private_subnet_number = 1
      }
      b = {
        availability_zone_id  = "eun1-az2"
        public_subnet_number  = 1
        private_subnet_number = 1
      }
    }
  }

  expect_failures = [var.availability_zones]
}

run "reject_cross_tier_overlap" {
  command = plan

  variables {
    availability_zones = {
      a = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 16
        private_subnet_number = 1
      }
      b = {
        availability_zone_id  = "eun1-az2"
        public_subnet_number  = 1
        private_subnet_number = 2
      }
    }
  }

  expect_failures = [var.availability_zones]
}

run "reject_out_of_range_subnet" {
  command = plan

  variables {
    availability_zones = {
      a = {
        availability_zone_id  = "eun1-az1"
        public_subnet_number  = 256
        private_subnet_number = 1
      }
      b = {
        availability_zone_id  = "eun1-az2"
        public_subnet_number  = 1
        private_subnet_number = 2
      }
    }
  }

  expect_failures = [var.availability_zones]
}
