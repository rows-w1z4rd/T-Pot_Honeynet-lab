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

## Test 2 — SSH authentication (fake credentials)
- **Goal:** see how Cowrie logs login attempts
- **Source → target:** ADMIN_IP_2 (Kali) → hive, port 22 (Cowrie)
- **Time (UTC):** 15:59:07 – 16:01:09
- **Command:** `ssh -o PubkeyAuthentication=no d1test@<hive>` + passwords d1pass1, d1pass2, d1pass3
- **Expected:** 3 × `cowrie.login.failed`
- **Observed:** 2 × login.failed, then **login.success on the 3rd attempt** (Cowrie accepts after a
  random number of tries to keep attackers engaged). Fake shell: banner "QNAP NAS", hostname `NAS4BAY`.
  Client banner logged: `SSH-2.0-OpenSSH_9.9p1 Debian-3`. Commands `date -u` and `exit` logged.
  13 Cowrie events: connect → version → kex → failed ×2 → success → size/var/params → commands → closed
- **Kibana query:** `src_ip : ADMIN_IP_2` + filter `type.keyword: Cowrie`, 15:58–16:02 UTC
- **Remark:** an "accepted" login is not a compromise: the session runs in an emulated shell.

## Test 3 — SSH interaction (harmless commands)
- **Goal:** see what Cowrie answers to basic commands and how it logs them
- **Source → target:** ADMIN_IP_2 (Kali) → hive, port 22 (Cowrie)
- **Time (UTC):** 16:16:42 – 16:17:56
- **Command:** `ssh ... d1test@<hive>` (password d1pass3), then `whoami`, `pwd`, `ls`, `uname -a`, `tree`, `exit`
- **Expected:** one `cowrie.command.input` per command, fake answers
- **Observed:**
  - Login accepted on the 1st try: Cowrie remembers credentials it already accepted from this IP (Test 2)
  - `whoami` → `d1test` · `pwd` → `/home/d1test` · `ls` → empty
  - `uname -a` → `Linux NAS4BAY 5.10.60-qnap #1 SMP Tue Sep 12 01:23:45 CST 2023 x86_64 GNU/Linux`
  - `tree` → `command not found`, logged as `cowrie.command.input` **and** `cowrie.command.failed`
  - 16 Cowrie events: connect → version → kex → success → size/var/params → 6 commands (+1 failed) → closed
- **Kibana query:** `src_ip : ADMIN_IP_2` + filter `type.keyword: Cowrie`, 16:16–16:18 UTC
- **Remark:** fingerprinting clues: empty home folder, too-neat build time (01:23:45),
  `whoami` echoes any username. `command.failed` events show what attackers try that Cowrie can't fake.

## Test 4 — HTTP requests (web honeypot Snare/Tanner)
- **Goal:** see how the web honeypot answers and logs HTTP requests
- **Source → target:** ADMIN_IP_2 (Kali) → hive, port 80 (Snare → Tanner)
- **Time (UTC):** 16:32:30 – 16:33:02
- **Command:** `curl -sS -m 10 -D - -o /dev/null -A "d1-test-agent" http://<hive>/{,admin,login}`
- **Expected:** 3 Tanner events with path, method, user-agent
- **Observed:**
  - curl: `/` → 200 (13,383 bytes), `/admin` and `/login` → 404
  - Header `Server: Python/3.12 aiohttp/3.13.5`: a fake "QNAP NAS" served by a Python web server = fingerprint
  - Kibana: 3 Tanner events, method GET, `headers.user-agent: d1-test-agent`
  - `status` = 200 for all 3, even the two 404s: this field is not what the client received
  - `detection.name: index` (type 1) for all 3: plain page requests, no attack
  - Same `sess_uuid` for the 3 requests even though curl never sent the cookie back:
    Tanner links requests into one session without needing the cookie
  - Port 80 open here, but "filtered" in Test 1 (to re-check)
- **Kibana query:** `src_ip : ADMIN_IP_2 and type : "Tanner"`, 16:30–16:35 UTC
- **Remark:** check logs against the client side: one field (`status`) is misleading on its own.
