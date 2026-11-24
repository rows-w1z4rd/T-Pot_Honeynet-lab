# Logbook — T-Pot honeynet

All times in UTC.

## 2026-11-24
- 02:24 — VM `tpot-hive` created by Terraform (europe-west1, e2-standard-4, 200 GB)
- ~02:30 — `exim4` (port 25) disabled: conflicted with the Mailoney honeypot
- 03:04 — T-Pot 24.04.1 installed (Hive, non-root user); SSH tested on 64295 before reboot
- 03:05 — reboot; 39 containers running; LLMNR (port 5355) disabled
- 03:25 — community data sharing (ewsposter) turned OFF
- 03:29 — T-Pot daily reboot (cron `29 3 * * *`)
- Admin ports 64294/64295/64297 tested CLOSED from an unauthorised IP (Cloud Shell)
- **03:36:45 — T0: decoys exposed (`allow-decoys`)**
- 03:36:59 — first external event: SYN scan (Suricata "ET SCAN NMAP -sS"), +14 s after T0
- ~04:00 — Health check: disk 8% (14/197 GB), RAM 8.5/15 GiB, 0 containers restarting
- ~13:46 UTC — health: disk 15/197 GB (8%), RAM 9.4/15 GiB, 0 restarting, uptime 10h16
- ~15:xx UTC — admin home IP changed (ADMIN_IP_1 → ADMIN_IP_2); allow-admin updated via Terraform
- ~22:30 UTC: Kibana alerting enabled. Encryption key added via a custom kibana.yml mounted read-only (key kept on the VM only, never in the repo).
- 22:36 UTC — Alert rule "Brute force: >20 failed logins in 5 min from one IP" created;
  first alert fired on its first run (an active SSH brute-forcer)
