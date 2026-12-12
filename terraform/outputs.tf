output "hive_ip" {
  description = "Public IP of the hive"
  value       = google_compute_address.hive.address
}

output "ssh_hive" {
  description = "SSH command to log in to the hive (port 64295)"
  value       = "ssh -i ${trimsuffix(var.ansible_pub_key_path, ".pub")} -p 64295 tpotadmin@${google_compute_address.hive.address}"
}

output "ssh_sensor" {
  description = "SSH command to log in to the sensor (port 64295)"
  value       = "ssh -i ${trimsuffix(var.ansible_pub_key_path, ".pub")} -p ${var.enable_sensor_bootstrap_ssh ? 22 : 64295} tpotadmin@${google_compute_address.sensor.address}"
}

output "web_ui" {
  description = "T-Pot web interface (works after install)"
  value       = "https://${google_compute_address.hive.address}:64297"
}

output "sensor_ip" {
  description = "Public IP of the sensor"
  value       = google_compute_address.sensor.address
}

output "sensor_private_ip" {
  description = "Private IP of the sensor inside the VPC (used to reach the hive)"
  value       = google_compute_instance.sensor.network_interface[0].network_ip
}
