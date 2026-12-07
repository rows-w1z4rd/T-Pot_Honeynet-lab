# Sensor tests (Dec 7 2026)

Sensor: tpot-sensor, us-east1-b, private IP 10.10.2.2.
Hive running. Tests run from the sensor before the T-Pot install.

| # | Test | Command | Expected | Result |
|---|------|---------|----------|--------|
| 1 | SSH with Ansible key (port 22) | `ssh -i ~/.ssh/ansible_ed25519 tpotadmin@<sensor_ip>` | login | OK |
| 2 | Web egress 443 | `curl -sI https://deb.debian.org` | HTTP 200 | HTTP/2 200 |
| 3 | Sensor → hive 64294 (private) | `bash -c '</dev/tcp/10.10.1.3/64294'` | OPEN | OPEN |
| 4 | Anti-pivot (other port) | `bash -c '</dev/tcp/1.1.1.1/22'` | CLOSED | CLOSED |
