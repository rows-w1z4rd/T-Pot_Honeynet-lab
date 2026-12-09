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
  ansible_ssh_key_metadata = "${var.ssh_user}:${trimspace(file(pathexpand(var.ansible_pub_key_path)))}"
}

resource "google_compute_instance" "sensor" {
  name         = "tpot-sensor"
  machine_type = var.sensor_machine_type
  zone         = var.sensor_zone
  tags         = ["tpot-sensor"]


  boot_disk {
    initialize_params {
      image = data.google_compute_image.debian.self_link
      size  = var.sensor_disk_gb
      type  = "pd-balanced"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.sensor.id

    access_config {
      nat_ip = google_compute_address.sensor.address
    }
  }

  metadata = {
    ssh-keys               = local.ansible_ssh_key_metadata
    enable-oslogin         = "False"
    block-project-ssh-keys = "True"
  }

  shielded_instance_config {
    enable_secure_boot = true
  }

  labels = {
    project = "tpot-honeynet"
    role    = "sensor"
  }

  lifecycle {
    ignore_changes = [boot_disk[0].initialize_params[0].image]
  }
}

# The hive accepts sensor logs on 64294, only from the sensor (inside the VPC).
resource "google_compute_firewall" "allow_sensor_to_hive" {
  name        = "allow-sensor-to-hive"
  network     = google_compute_network.vpc.id
  direction   = "INGRESS"
  priority    = 100
  source_tags = ["tpot-sensor"]
  target_tags = ["tpot-hive"]

  allow {
    protocol = "tcp"
    ports    = ["64294"]
  }
}

# Admin access to the sensor: real SSH (64295), from MY IP only.
resource "google_compute_firewall" "allow_sensor_admin" {
  name          = "allow-sensor-admin"
  network       = google_compute_network.vpc.id
  direction     = "INGRESS"
  priority      = 100
  source_ranges = [var.admin_cidr]
  target_tags   = ["tpot-sensor"]

  allow {
    protocol = "tcp"
    ports    = ["64295"]
  }
}

# Temporary: SSH on 22 from MY IP, only while installing T-Pot on the sensor.
resource "google_compute_firewall" "allow_sensor_bootstrap_ssh" {
  count = var.enable_sensor_bootstrap_ssh ? 1 : 0

  name          = "allow-sensor-bootstrap-ssh"
  network       = google_compute_network.vpc.id
  direction     = "INGRESS"
  priority      = 100
  source_ranges = [var.admin_cidr]
  target_tags   = ["tpot-sensor"]

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}

# ==================== SENSOR OUTBOUND ====================

# The sensor may reach the web (80/443): updates, T-Pot install, Docker images.
resource "google_compute_firewall" "allow_sensor_egress_web" {
  name               = "allow-sensor-egress-web"
  network            = google_compute_network.vpc.id
  direction          = "EGRESS"
  priority           = 1000
  destination_ranges = ["0.0.0.0/0"]
  target_tags        = ["tpot-sensor"]

  allow {
    protocol = "tcp"
    ports    = ["80", "443"]
  }
}

# The sensor may send its logs to the hive subnet, on 64294 only.
resource "google_compute_firewall" "allow_sensor_egress_hive" {
  name               = "allow-sensor-egress-hive"
  network            = google_compute_network.vpc.id
  direction          = "EGRESS"
  priority           = 1000
  destination_ranges = [google_compute_subnetwork.hive.ip_cidr_range]
  target_tags        = ["tpot-sensor"]

  allow {
    protocol = "tcp"
    ports    = ["64294"]
  }
}

# Everything else going out from the sensor is blocked (anti-pivot).
resource "google_compute_firewall" "deny_sensor_egress_all" {
  name               = "deny-sensor-egress-all"
  network            = google_compute_network.vpc.id
  direction          = "EGRESS"
  priority           = 65000
  destination_ranges = ["0.0.0.0/0"]
  target_tags        = ["tpot-sensor"]

  deny {
    protocol = "all"
  }
}

# THE BAIT for the sensor: open to the whole internet. Off until checks pass.
resource "google_compute_firewall" "allow_sensor_decoys" {
  count = var.expose_sensor_decoys ? 1 : 0

  name          = "allow-sensor-decoys"
  network       = google_compute_network.vpc.id
  direction     = "INGRESS"
  priority      = 1000
  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["tpot-sensor"]

  allow {
    protocol = "tcp"
    ports    = ["1-64000"]
  }

  allow {
    protocol = "udp"
    ports    = ["1-64000"]
  }
}
