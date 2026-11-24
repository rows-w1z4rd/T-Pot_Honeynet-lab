# A private network just for this project.
resource "google_compute_network" "vpc" {
  name                    = "tpot-vpc"
  auto_create_subnetworks = false
}

# One subnet in Belgium for the hive.
resource "google_compute_subnetwork" "hive" {
  name          = "tpot-hive-subnet"
  region        = var.hive_region
  network       = google_compute_network.vpc.id
  ip_cidr_range = "10.10.1.0/24"
}

# A static public IP for the hive.
resource "google_compute_address" "hive" {
  name   = "tpot-hive-ip"
  region = var.hive_region
}
