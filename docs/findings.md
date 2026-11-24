# Findings — real attackers (Part E)

Window: T0 (2026-11-24 03:36:45 UTC) → 18:35 UTC. Own IPs excluded.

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
- **Secret / source-code hunting:** `/.env`, `/.git/logs/HEAD`, `/.svn/entries`, `/robots.txt`
- **IoT exploitation:** `/boaform/admin/formLogin` (fiber-router login, botnet target) — 4 requests
- **Tools:** `Go-http-client` 19.5%, bare `Mozilla/5.0` 6.1% → scripts, not browsers
- **Tanner detection:** 99.4% `index` — bots look around, almost no SQLi/LFI attempts
- **GeoIP:** US 39%, NL 18%, DE 9% — cloud hosting countries, not attacker locations
