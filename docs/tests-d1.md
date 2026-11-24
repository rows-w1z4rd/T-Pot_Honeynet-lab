- **Observed:** 1,538 events in ~5 s (filter: excluding ports 64295/64297):
  P0f 71.5%, Suricata 20.7%, Honeytrap 5.1%, Dionaea/Miniprint/Cowrie/ConPot/RDP/Sentrypeer < 1% each.
  Suricata flow records: 1 SYN out / 1 RST back per port → SYN (half-open) scan.
  Alerts: "ET SCAN Suspicious inbound to MSSQL port 1433", "…to PostgreSQL port 5432".
  NOT triggered: "ET SCAN NMAP -sS" (seen for external scanners).
- **Kibana query:** `src_ip : ADMIN_IP_1` + filter `NOT DestPort is one of 64295, 64297`, 14:15–14:20 UTC
