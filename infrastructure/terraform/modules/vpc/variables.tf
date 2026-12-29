variable "name" {
  description = "Resource naming prefix."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,47}$", var.name))
    error_message = "Name must be 3 to 48 lowercase alphanumeric or hyphen characters."
  }
}

variable "vpc_cidr" {
  description = "Canonical RFC1918 IPv4 /16 network."
  type        = string

  validation {
    condition = (
      can(cidrnetmask(var.vpc_cidr)) &&
      can(regex(
        "^(10\\.[0-9]{1,3}\\.0\\.0|172\\.(1[6-9]|2[0-9]|3[01])\\.0\\.0|192\\.168\\.0\\.0)/16$",
        var.vpc_cidr
      ))
    )
    error_message = "The VPC must use a valid private IPv4 /16 CIDR."
  }
}

variable "availability_zones" {
  description = "Stable AZ identifiers and subnet allocation numbers."

  type = map(object({
    availability_zone_id  = string
    public_subnet_number  = number
    private_subnet_number = number
  }))

  validation {
    condition     = length(var.availability_zones) >= 2
    error_message = "At least two Availability Zones are required."
  }

  validation {
    condition = length(distinct([
      for zone in values(var.availability_zones) :
      zone.availability_zone_id
    ])) == length(var.availability_zones)

    error_message = "Availability Zone identifiers must be unique."
  }

  validation {
    condition = alltrue([
      for zone in values(var.availability_zones) :
      zone.public_subnet_number >= 0 &&
      zone.public_subnet_number <= 255 &&
      floor(zone.public_subnet_number) == zone.public_subnet_number &&
      zone.private_subnet_number >= 0 &&
      zone.private_subnet_number <= 15 &&
      floor(zone.private_subnet_number) == zone.private_subnet_number
    ])

    error_message = "Subnet allocation numbers must be valid integers."
  }

  validation {
    condition = (
      length(distinct([
        for zone in values(var.availability_zones) :
        zone.public_subnet_number
      ])) == length(var.availability_zones) &&
      length(distinct([
        for zone in values(var.availability_zones) :
        zone.private_subnet_number
      ])) == length(var.availability_zones)
    )

    error_message = "Subnet allocation numbers must be unique within each tier."
  }

  validation {
    condition = alltrue(flatten([
      for public_zone in values(var.availability_zones) : [
        for private_zone in values(var.availability_zones) :
        floor(public_zone.public_subnet_number / 16) !=
        private_zone.private_subnet_number
      ]
    ]))

    error_message = "Public and private subnet address ranges must not overlap."
  }
}

variable "tags" {
  description = "Common resource tags."
  type        = map(string)
  default     = {}
}
