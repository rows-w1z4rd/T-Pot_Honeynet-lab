# Findings — real attackers (Part E)

Window: T0 (2026-11-24 03:36:45 UTC) → 22:00 UTC. Own IPs excluded.

## F1 — One web scanner = ~92% of web traffic
- **Source:** 1 IP (80.94.95.x), hosting provider SS-Net, GeoIP Romania
- **User-agent:** fake 2011 Android phone (HTC Desire HD); one single Tanner session
- **Phase 1 (17:00–17:03, ~100 req/min):** secret hunting — `/site.zip`, `.env` in every folder
  (`/system/.env`, `/src/.env`…), plus a random path (`/hjj5756cqut1c4`) to test if the server
  answers "yes" to everything (honeypot / catch-all detection)
- **Phase 2 (17:03 → still running, ~10–20 req/min):** crawls every link of Snare's fake wiki
  (`load.php`, `Special:…`) — trapped in an endless site
- **Proof it's a bot:** paths contain `&amp;` (HTML not decoded — a browser never does that)
- **MITRE ATT&CK:** T1595 Active Scanning, T1552.001 Credentials in Files
- **Lesson:** 1,000+ events ≠ 1,000 attackers → count unique IPs/sessions, not events

## F2 — The rest of the web traffic (87 requests)
- **Self-declared scanners:** Censys, zgrab, Palo Alto Cortex Xpanse, InternetMeasurement, ForestEngine
- **Secret / source-code hunting:** `/.env`, `/.env.local`, `/.git/config`, `/.git/logs/HEAD`,
  `/.svn/entries`, `/robots.txt`
- **IoT exploitation:** `/boaform/admin/formLogin` (fiber-router login, botnet target) — 4 requests
- **Tools:** `Go-http-client` 19.5%, bare `Mozilla/5.0` 6.1% → scripts, not browsers
- **Tanner detection:** 99.4% `index` — bots look around, almost no SQLi/LFI attempts
- **GeoIP:** US 39%, NL 18%, DE 9% — cloud hosting countries, not attacker locations

## F3 — SSH/Telnet overview (Cowrie, 5,591 events)
- SSH 76% / Telnet 24% (sample of the latest 5,000 events)
- Most sessions only "knock": connect → banner/key exchange → close (inventory scanning)
- Logins: ~16% failed vs ~1% "accepted" — Cowrie's random accept, not good passwords
- Top 3 IPs ≈ 65% of the sample (213.177.179.x, 2.57.122.x, 195.178.110.x)
- SSH clients: `SSH-2.0-Go` 94% — libraries and tools (Go, paramiko, libssh, ZGrab, Nmap),
  not real clients (compare D1: Kali `OpenSSH_9.9p1`)
- Protocol confusion: a TLS ClientHello (`\x16\x03\x03…`) sent to Telnet was logged as a
  username/password — and even marked `login.success`

## F4 — Detailed attack: SSH brute force (213.177.179.x) — the 12:00–13:30 spike
- **2,194 events = 39%** of all Cowrie traffic, 12:11 → 13:33 UTC (~82 min)
- Client `SSH-2.0-Go`; usernames `users` (~157), `wiki` (~157), `root` (~124) — ~438 attempts,
  matching the event count (exact numbers from the dashboard, not a sample)
- Passwords from a simple wordlist: `99999999`, `mmmmmm`, `ssssss`, `qazxsw`…
- **One attempt per connection** (connect → kex → 1 login → close, every ~4 s) —
  avoids "max tries per connection" limits
- Accepted by Cowrie: 1 login (random accept), no command typed after — credential harvesting
- Network: Feo Prest SRL; GeoIP: Iran — ASN and GeoIP disagree
- **MITRE ATT&CK:** T1110.001 Brute Force: Password Guessing

## F5 — Detailed attack: Mirai-style Telnet bot (160.119.66.x)
- **162 events in 10 seconds** (08:21:39 → 08:21:49), Telnet only — a session every ~0.4 s
- Each session: 1 factory password (`root`/empty, `guest/guest`, `default/default`,
  `support/support`) → `enable`/`linuxshell` → `system`/`sh` ("accepted")
- `enable` → `system` → `sh` = key sequence to escape a router's restricted menu into a shell
- Then `ls /home; /bin/busybox BOTNET` — checks it is a real busybox shell
- **Download attempt:** `hxxp://160.119.66[.]x/bins/kla.sh` — the attacker hosts its own loader
  script; download **failed** (port 80 allowed by our egress rule → server likely offline)
- `ip_rep`: bad reputation; network Alsycon B.V.; GeoIP: Seychelles
- **MITRE ATT&CK:** T1078.001 Default Accounts, T1059.004 Unix Shell,
  T1083 File and Directory Discovery, T1105 Ingress Tool Transfer

## F6 — SIP toll-fraud scanner on Sentrypeer (85.184.251.x)
- **7,061 Sentrypeer events** (~19,300 incl. Suricata flows), ~17:30 → 18:30 UTC,
  UDP 5060; network IONOS SE (hosting), GeoIP Germany — explains much of the "Germany" slice
- SIP methods: INVITE ~33% / ACK ~67% (sample) — **no REGISTER**: tries to place calls
  without authenticating (open-relay test)
- Same destination number (`+1 442 319 xxxx`) with every dial prefix: `9*`, `9+`, `9++`,
  `##`, `###`, `#*0`…`#*4` — searching for the prefix that makes a PBX dial out
- `sip_user_agent` rotates on almost every request (Asterisk, FreeSWITCH, FRITZ!Box,
  OpenSIPS, ADTRAN… "Other" 98%) — evades user-agent blocklists
- Tool signature still visible: SDP `s=SIP Scan Call`, Call-ID prefix `ab00day-w10-`
- Goal: find an open PBX to resell or abuse for paid calls (toll fraud)
- **MITRE ATT&CK:** T1595 Active Scanning; closest impact technique T1496 Resource Hijacking
  (toll fraud has no dedicated ATT&CK technique)
- A second, larger SIP flood around 20:00 UTC came from a different IP (not analysed)

## Detection — Kibana alert rule
- **Rule:** Elasticsearch query, `cowrie.login.failed` (own IPs excluded),
  grouped per `src_ip`, **> 20 events in 5 min**, checked every minute, no actions
- **Test query:** matched 1 group in the last 5 min, before the rule was even saved
- **Result:** first alert **Active** at 22:36 UTC, on the rule's first run —
  45 failed logins in 5 min from one IP (77.239.124.x), more than 2× the threshold
- **Why 20:** the F4 brute-forcer averaged ~27 failed logins per 5 min — a threshold of 20
  would have caught it automatically, without anyone opening Discover
- **Setup note:** T-Pot's Kibana ships without an encryption key, so alerting is disabled
  by default; fixed with a read-only config mount (key never leaves the VM)
