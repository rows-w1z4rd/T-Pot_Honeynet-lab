# Look up the latest Debian 13 image published by Google.
data "google_compute_image" "debian" {
  family  = "debian-13"
  project = "debian-cloud"
}

locals {
  # "user:public-key" - the format Google expects to install an SSH key on the VM.
  ssh_key_metadata = "${var.ssh_user}:${trimspace(file(var.ssh_pub_key_path))}"
}

resource "google_compute_instance" "hive" {
  name         = "tpot-hive"
  machine_type = var.hive_machine_type
  zone         = var.hive_zone
  tags         = ["tpot-hive"]

  boot_disk {
    initialize_params {
      image = data.google_compute_image.debian.self_link
      size  = var.hive_disk_gb
      type  = "pd-balanced"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.hive.id

    access_config {
      nat_ip = google_compute_address.hive.address
    }
  }

  metadata = {
    ssh-keys       = join("\n", [local.ssh_key_metadata, local.ansible_ssh_key_metadata])
    enable-oslogin = "FALSE"
  }

  shielded_instance_config {
    enable_secure_boot = true
  }

  labels = {
    project = "tpot-honeynet"
    role    = "hive"
  }

  lifecycle {
    ignore_changes = [boot_disk[0].initialize_params[0].image]
  }
}
