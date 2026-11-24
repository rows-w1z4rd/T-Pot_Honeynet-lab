# Admin access: real SSH (64295) + T-Pot web UI (64297), from MY IP only.
resource "google_compute_firewall" "allow_admin" {
  name          = "allow-admin"
  network       = google_compute_network.vpc.id
  direction     = "INGRESS"
  priority      = 100
  source_ranges = [var.admin_cidr]
  target_tags   = ["tpot-hive"]

  allow {
    protocol = "tcp"
    ports    = ["64295", "64297"]
  }
}

# Temporary: SSH on 22 from MY IP, only while installing T-Pot.
resource "google_compute_firewall" "allow_bootstrap_ssh" {
  count = var.enable_bootstrap_ssh ? 1 : 0

  name          = "allow-bootstrap-ssh"
  network       = google_compute_network.vpc.id
  direction     = "INGRESS"
  priority      = 100
  source_ranges = [var.admin_cidr]
  target_tags   = ["tpot-hive"]

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}

# THE BAIT: open to the whole internet. Off until hardening is proven. Turning it on = T0.
resource "google_compute_firewall" "allow_decoys" {
  count = var.expose_decoys ? 1 : 0

  name          = "allow-decoys"
  network       = google_compute_network.vpc.id
  direction     = "INGRESS"
  priority      = 1000
  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["tpot-hive"]

  allow {
    protocol = "tcp"
    ports    = ["1-64000"]
  }

  allow {
    protocol = "udp"
    ports    = ["1-64000"]
  }
}

# ==================== OUTBOUND ====================

# The VM may reach the web (80/443): system updates, T-Pot install, Docker images.
resource "google_compute_firewall" "allow_egress_web" {
  name               = "allow-egress-web"
  network            = google_compute_network.vpc.id
  direction          = "EGRESS"
  priority           = 1000
  destination_ranges = ["0.0.0.0/0"]
  target_tags        = ["tpot-hive"]

  allow {
    protocol = "tcp"
    ports    = ["80", "443"]
  }
}

# Everything else going out is blocked (anti-pivot).
# 65000 beats GCP's hidden "allow all egress" rule (65535).
resource "google_compute_firewall" "deny_egress_all" {
  name               = "deny-egress-all"
  network            = google_compute_network.vpc.id
  direction          = "EGRESS"
  priority           = 65000
  destination_ranges = ["0.0.0.0/0"]
  target_tags        = ["tpot-hive"]

  deny {
    protocol = "all"
  }
}
