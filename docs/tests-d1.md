# D1 — Controlled tests (only against our own hive)

## Test 1 — Reconnaissance (port scan)
- **Goal:** see how the platform logs a port scan
- **Source → target:** ADMIN_IP_1 (Kali, via home router) → hive
- **Time (UTC):** 14:17:30 – 14:18:29
- **Command:** `sudo nmap -Pn --top-ports 100 <hive>`
- **Expected:** a scan alert in Suricata, connection logs on the honeypots
- **Result (nmap):** 20/100 ports open (ftp, ssh, telnet, smtp, http, smb, mysql, rdp, vnc…), 80 filtered

- **Observed:** 1,538 events in ~5 s (filter: excluding ports 64295/64297):
  P0f 71.5%, Suricata 20.7%, Honeytrap 5.1%, Dionaea/Miniprint/Cowrie/ConPot/RDP/Sentrypeer < 1% each.
  Suricata flow records: 1 SYN out / 1 RST back per port → SYN (half-open) scan.
  Alerts: "ET SCAN Suspicious inbound to MSSQL port 1433", "…to PostgreSQL port 5432".
  NOT triggered: "ET SCAN NMAP -sS" (seen for external scanners).
- **Kibana query:** `src_ip : ADMIN_IP_1` + filter `NOT DestPort is one of 64295, 64297`, 14:15–14:20 UTC

- **Remark:** 20 unrelated services open on one host → easy honeypot fingerprint
