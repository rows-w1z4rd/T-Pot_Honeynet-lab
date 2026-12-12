variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "admin_cidr" {
  description = "My public IP as x.x.x.x/32 - the only source allowed on admin ports"
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0)) && endswith(var.admin_cidr, "/32")
    error_message = "admin_cidr must be ONE IP written as x.x.x.x/32."
  }

}
variable "ssh_user" {
  description = "Linux user created on the VM (not 'tpot', which T-Pot reserves)"
  type        = string
  default     = "tpotadmin"
}

variable "ssh_pub_key_path" {
  description = "Path to the SSH PUBLIC key (.pub) on the laptop"
  type        = string

}

variable "hive_region" {
  description = "GCP region for the hive VM and its subnet"
  type        = string
  default     = "europe-west1"
}

variable "hive_zone" {
  description = "GCP zone for the hive VM (must be inside hive_region)"
  type        = string
  default     = "europe-west1-b"
}

variable "hive_machine_type" {
  description = "T-pot README : a hive needs 16 GB ram"
  type        = string
  default     = "e2-standard-4"
}

variable "hive_disk_gb" {
  description = "T-pot README : a hive needs 256 gb ssd"
  type        = number
  default     = 200
}

variable "enable_bootstrap_ssh" {
  description = "true= port 22 open to my ip for the install. false after the install"
  type        = bool
  default     = true
}

variable "expose_decoys" {
  description = "false =honeypots closed . true only after hardening is proven = T0"
  type        = bool
  default     = false

}

variable "sensor_region" {
  description = "GCP region for the sensor VM and its subnet"
  type        = string
  default     = "us-east1"
}

variable "sensor_zone" {
  description = "GCP zone for the sensor VM (must be inside sensor_region)"
  type        = string
  default     = "us-east1-b"
}

variable "ansible_pub_key_path" {
  description = "Public key of the Ansible control node (workbox VM)"
  type        = string
  default     = "~/.ssh/ansible_ed25519.pub"
}

variable "sensor_machine_type" {
  description = "t-pot readme says the the sensor need 8gb"
  type        = string
  default     = "e2-standard-2"
}

variable "sensor_disk_gb" {
  description = "T-pot readme says the sensor need  128gb ssd"
  type        = number
  default     = 128
}

variable "enable_sensor_bootstrap_ssh" {
  description = "true = port 22 open to my ip for the sensor install. flase after the install"
  type        = bool
  default     = false
}

variable "expose_sensor_decoys" {
  description = "false = sensor honeypots closed. true = open to the internet"
  type        = bool
  default     = false
}
