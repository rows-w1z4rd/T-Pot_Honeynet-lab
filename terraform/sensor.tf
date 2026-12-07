resource "google_compute_subnetwork" "sensor" {
  name          = "tpot-sensor-subnet"
  region        = var.sensor_region
  network       = google_compute_network.vpc.id
  ip_cidr_range = "10.10.2.0/24"
}

resource "google_compute_address" "sensor" {
  name   = "tpot-sensor-ip"
  region = var.sensor_region
}

locals {
  sensor_ssh_key_metadata = "${var.ssh_user}:${trimspace(file(pathexpand(var.ansible_pub_key_path)))}"
}
