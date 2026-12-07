output "hive_ip" {
  description = "Public IP of the hive"
  value       = google_compute_address.hive.address
}

output "ssh_before_install" {
  description = "SSH command BEFORE T-Pot is installed (port 22)"
  value       = "ssh -i ${trimsuffix(var.ssh_pub_key_path, ".pub")} ${var.ssh_user}@${google_compute_address.hive.address}"
}

output "ssh_after_install" {
  description = "SSH command AFTER T-Pot is installed (port 64295)"
  value       = "ssh -i ${trimsuffix(var.ssh_pub_key_path, ".pub")} -p 64295 ${var.ssh_user}@${google_compute_address.hive.address}"
}

output "web_ui" {
  description = "T-Pot web interface (works after install)"
  value       = "https://${google_compute_address.hive.address}:64297"
}

output "sensor_ip" {
  value = google_compute_address.sensor.address
}

output "sensor_private_ip" {
  value = google_compute_instance.sensor.network_interface[0].network_ip
}
