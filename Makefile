# Short commands for the T-Pot Honeynet project.
# Run `make` (or `make help`) to list them.


HIVE_ZONE	:= europe-west1-b
SENSOR_ZONE	:= us-east1-b

.DEFAULT_GOAL := help
.PHONY: help plan apply status stop start myip ssh-hive ssh-sensor \
		check-cert fix-cert install-sensor join-sensor lint stats

help: ## Show this list
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-15s %s\n", $$1, $$2}'

# Terraform
plan: ## Show what Terraform would change
	terraform -chdir=terraform plan

apply: ## Apply Terraform changes
	terraform -chdir=terraform apply

# VMs
status: ## Show if the VMs are running or stopped
	gcloud compute instances list --filter="name~^tpot-" --format="table(name,zone.basename(),status())"

stop: ## Stop both VMs
	gcloud compute instances stop tpot-hive --zone=$(HIVE_ZONE)
	gcloud compute instances stop tpot-sensor --zone=$(SENSOR_ZONE)

start: ## Start both VMs
	gcloud compute instances start tpot-hive --zone=$(HIVE_ZONE)
	gcloud compute instances start tpot-sensor --zone=$(SENSOR_ZONE)

# Access
myip: ## Compare your public IP with admin_cidr in tfvars
	@echo "Your public IP now: $$(curl -s https://api.ipify.org)"
	@grep admin_cidr terraform/terraform.tfvars

update-ip: ## Put my current IP into admin_cidr, then apply (promted, doesnt apply unless typed yes)
	@IP=$$(curl -s https://api.ipify.org); \
	echo "$$IP" | grep -Eq '^[0-9]{1,3}(\.[0-9]{1,3}){3}$$' || { echo "Could not get a valid IP, nothing changed."; exit 1; }; \
	sed -i -E "s|^(admin_cidr[[:space:]]*=[[:space:]]*\")[^\"]*\"|\1$$IP/32\"|" terraform/terraform.tfvars; \
	echo "admin_cidr set to $$IP/32"
	terraform -chdir=terraform apply

ssh-hive: ## SSH into the hive
	@eval "$$(terraform -chdir=terraform output -raw ssh_hive)"

ssh-sensor: ## SSH into the sensor
	@eval "$$(terraform -chdir=terraform output -raw ssh_sensor)"

tunnel: ## Open an SSH tunnel to the hive's Elasticsearch (Ctrl+C to close)
	@eval "$$(terraform -chdir=terraform output -raw ssh_hive) -N -L 64298:127.0.0.1:64298"

stats: ## Export stats from Elasticsearch (run make tunnel first)
	python3 scripts/export_stats.py

#Ansible
check-cert: ## Check the hive certificate
	cd ansible && ansible-playbook playbooks/check_hive_cert.yml

fix-cert: ## Fix the hive certificate
	cd ansible && ansible-playbook playbooks/fix_hive_cert.yml

install-sensor: ## Install T-Pot on the sensor
	cd ansible && ansible-playbook playbooks/install_sensor.yml

join-sensor: ## Connect the sensor to the hive
	cd ansible && ansible-playbook playbooks/join_sensor.yml

# Checks
lint: ## Run all local checks on every file
	pre-commit run --all-files
