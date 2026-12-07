resource "google_compute_subnetwork" "sensor" {
  name          = "tpot-sensor-subnet"
  region        = var.sensor_region
  network       = google_compute_network.vpc.id
  ip_cidr_range = "10.10.2.0/24"
}
