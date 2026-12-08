output "hive_ip" {
  description = "Public IP of the hive"
  value       = google_compute_address.hive.address
}

output "ssh_hive" {
  value = "ssh -i ${trimsuffix(var.ansible_pub_key_path, ".pub")} -p 64295 tpotadmin@${google_compute_address.hive.address}"
}

output "ssh_sensor" {
  value = "ssh -i ${trimsuffix(var.ansible_pub_key_path, ".pub")} -p ${var.enable_sensor_bootstrap_ssh ? 22 : 64295} tpotadmin@${google_compute_address.sensor.address}"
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
