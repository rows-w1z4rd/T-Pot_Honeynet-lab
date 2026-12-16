# T-Pot Honeynet

**A two-node honeynet on Google Cloud, built and run as code.** Two VMs, one in Belgium and one in South
Carolina, run about twenty fake services each and record everything that connects to them.

A honeypot is a machine that pretends to be a real service, such as an SSH server, a website or a
database, but has no real users and nothing to protect. Nobody has a reason to connect to it, so every
connection it gets is a scan or an attack. This project uses [T-Pot](https://github.com/telekom-security/tpotce),
an open-source honeypot platform made by Deutsche Telekom Security. One install brings about twenty
honeypots, a network IDS and the Elastic stack to view it all.

It started as a single node on Google Cloud, deployed with Terraform, exposed for 44 hours and analysed.
It then grew into a small honeynet: a second node in another region, installed and joined by Ansible,
remote Terraform state, local checks and CI on every commit, a Makefile for daily use, and an export of
the results, with the captured malware looked up on MalwareBazaar.

`Google Cloud (Compute Engine, VPC, Cloud Storage)` · `Terraform` · `Ansible` · `T-Pot 24.04.1` ·
`Elasticsearch + Kibana 9.3` · `Suricata` · `GitHub Actions` · `pre-commit + gitleaks + tflint`

![CI](https://github.com/rows-w1z4rd/T-Pot_Honeynet-lab/actions/workflows/ci.yml/badge.svg)

![Overview of the honeynet: the machines, how they connect, and the order it was built in](docs/img/honeynet-overview.svg)

![T-Pot attack map, both nodes live](docs/img/attack-map.gif)

*Live attack map of both nodes, from T-Pot's web UI.*

If you came to see how it was built, the short version is under
[Architecture at a glance](#architecture-at-a-glance). The problems met along the way are in
[Notes from building it](#notes-from-building-it).

---

## Contents
- [What it does](#what-it-does)
- [Results](#results)
- [What it caught](#what-it-caught)
- [The first 44 hours](#the-first-44-hours)
- [Four attacks, decoded](#four-attacks-decoded)
- [Screens](#screens)
- [Architecture at a glance](#architecture-at-a-glance)
- [How the sensor joins the hive](#how-the-sensor-joins-the-hive)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Run it](#run-it)
- [Design decisions](#design-decisions)
- [Notes from building it](#notes-from-building-it)
- [Known limits](#known-limits)
- [Roadmap / Future work](#roadmap--future-work)
- [Docs map](#docs-map)

---

## What it does

- **Builds the whole network from code**: Terraform creates the VPC, one subnet per node, a deny-by-default
  firewall and both VMs. One `terraform destroy` removes everything, and the state lives in a Cloud
  Storage bucket.
- **Exposes decoys, not the admin**: ports 1–64000 are open to the internet for the honeypots. The admin
  ports (SSH 64295, web UI 64297) sit above that range and only answer one IP address.
- **Runs about twenty honeypots per node**: Cowrie (SSH/Telnet), Dionaea (SMB, malware), Sentrypeer (SIP),
  RDPHoneypot, Tanner (web), Honeytrap (any other port) and more, plus Suricata, P0f and Fatt watching the
  traffic.
- **Adds a sensor with one command**: Ansible installs T-Pot on the second VM, creates its login on the hive,
  copies the hive's certificate and points it at the hive. Its events travel over TLS to the hive's
  Elasticsearch.
- **Detects brute force**: a Kibana rule fires when one IP fails more than 20 SSH logins in 5 minutes.
- **Checks every change**: gitleaks, `terraform fmt`, tflint and YAML checks run before each commit; GitHub
  Actions runs Terraform validate, tflint, ansible-lint and a full-history secret scan on every push.
- **Exports the numbers**: a script reads Elasticsearch and writes [docs/stats.md](docs/stats.md) and the
  [stats page](https://rows-w1z4rd.github.io/T-Pot_Honeynet-lab/); a second one looks the captured files up on
  MalwareBazaar.

---

## Results

<!-- STATS:START -->
| What | Count |
|---|---|
| Honeypot events | 1,882,824 |
| Network detections | 14,391,924 |
| All events in Elasticsearch | 16,294,759 |
| Countries | 117 |
| Networks (AS owners) | 996 |
| tpot-hive: 2026-11-24 to 2026-12-16 (13 days) | 1,604,901 |
| tpot-sensor: 2026-12-09 to 2026-12-16 (6 days) | 277,923 |

Last export: 2026-12-16 04:25 UTC. Full tables and chart: [docs/stats.md](docs/stats.md)
<!-- STATS:END -->

Elasticsearch holds far more events than the honeypot count. Suricata, P0f and Fatt watch the network and
write one entry for every connection, attack or not, so they make up most of the total. The honeypot count
keeps only the 20 decoys: what attackers actually sent to a fake service. Every event type, with the group
it was counted in, is listed in [docs/stats.md](docs/stats.md#all-event-types). Day by day, per category
and per node: [docs/stats.md](docs/stats.md) · [stats page](https://rows-w1z4rd.github.io/T-Pot_Honeynet-lab/)

---

## What it caught

### A remote-desktop campaign

After a first spike in the opening days (about 42,000 events on 26 November), the fake Windows Remote
Desktop (RDPHoneypot) went quiet: a few dozen events a day in early December. From 13 December that
changed: about 117,000 events that day, then about 680,000 on 15 December alone.
About 97 % of them came from a single hosting network, **MEVSPACE** (Poland), and they hit both regions,
Belgium and South Carolina. That one network accounts for about 59 % of all honeypot events.

### Who attacks

The attacks came from **996 different networks**. The top of the list:

- **Hosting and cloud providers**: MEVSPACE, Google, IONOS, Banatsync, Hydra, DigitalOcean.
- **China Mobile and Chinanet**, two Chinese mobile and home-internet providers.
- **Research scanners** (Censys, ONYPHE, Modat), companies that scan the whole internet to map it. They rank
  much lower in honeypot events than in raw traffic: ONYPHE sent about 149,000 events in total, but only
  about 13,000 reached a honeypot.

Full list: [docs/stats.md](docs/stats.md#top-10-networks).

### Captured malware

Cowrie lets a bot download or write files in its fake shell. It keeps each file, never runs it, and logs
its SHA-256. Each hash was looked up on [MalwareBazaar](https://bazaar.abuse.ch/), abuse.ch's public
malware database; only the hash was sent.

- **265 download events, 15 different files (not counting one empty file); 14 known to MalwareBazaar.**
- **Mirai**, the IoT botnet, in 5 files: shell scripts that fetch the real program, and binaries for
  router processors (MIPS). Four of them were **first reported on 13–14 December**, while the nodes
  were running.
- **Panchan**, a Go botnet, tagged `ssh` and `honeypot` on MalwareBazaar.
- **An SSH public key, written 143 times.** MalwareBazaar has listed this exact key since May 2021,
  tagged `Linux malware`.
- **One file seen 86 times is unknown to MalwareBazaar.** Only its hash survives; the file itself was no
  longer on the hive at export time.

Every file, with links: [docs/malware.md](docs/malware.md).

---

## The first 44 hours

The hive went live on 24 November 2026 (UTC):

| Time | Step |
|---|---|
| 02:24 | VM created by Terraform, decoy ports still closed |
| 03:04 | T-Pot installed as a non-root user |
| 03:25 | Community data sharing turned off |
| 03:36:45 | **T0**: decoy ports opened |
| 03:36:59 | **First scan, 14 seconds later** |

| Over the first 44 hours | |
|---|---|
| Honeypot events | 197,082 |
| Distinct source IPs | 7,626 |
| Busiest hour | ≈ 14,000 events |
| Time to first scan | 14 s |

![Events per hour by honeypot, first 44 hours](docs/img/events-per-hour-first-44h.png)

Before opening it to the internet, the hive was tested from a Kali VM: an `nmap` scan of the top 100 ports
(20 open, 1,538 events in 5 seconds), SSH logins (accepted on the third try), commands in Cowrie's fake
shell, and HTTP requests to Tanner. Two lessons from it: a Cowrie "session" is not a compromise, since
nothing really runs; and a log can lie, because Tanner answered 404 while Kibana recorded 200.

---

## Four attacks, decoded

None of them targeted this server specifically: each one ran the same steps against every address it
found. Source IPs are truncated.

| Attack | Honeypot | What it did | ATT&CK |
|---|---|---|---|
| SSH brute force | Cowrie | 2,194 events in 1 h 20 from `213.177.179.x`: one connection every 4 s, one password per connection | T1110.001 |
| Mirai-style bot | Cowrie (Telnet) | Factory passwords, escape from the router menu, then an attempt to download malware | T1078.001 · T1105 |
| VoIP toll fraud | Sentrypeer | 7,061 calls in one hour to a US number, trying every dialing prefix | T1595 · T1496 |
| Secret hunting | Tanner | `.env` and `.git/config` requested in every folder, then over 1,000 more requests | T1595.003 · T1552.001 |

Patterns across all sessions: the client `SSH-2.0-Go` appeared in 94 % of SSH sessions, at up to one
session every 0.4 s, so nearly all of it is automated. GeoIP is not attribution either: a single SIP bot
was enough to make the Philippines the second "attacking country".

---

## Screens

**T-Pot's Kibana dashboard**, both nodes, with the RDP campaign (RDPHoneypot, 851k) on top.
![Kibana T-Pot dashboard](docs/img/kibana-tpot-dashboard.png)

**Usernames, passwords and networks**: the credentials bots try, the networks they come from, and what
Suricata matched. Attacker IPs are blurred.
![Usernames, passwords, networks and Suricata signatures](docs/img/kibana-passwords-asn.png)

**Custom dashboard** built for this project, exported in
[exports/kibana-saved-objects.ndjson](exports/kibana-saved-objects.ndjson): the busiest source addresses
(blurred), countries, and the web paths scanners ask for (`/.env` among the first).
![Top sources, countries and web paths](docs/img/kibana-countries-paths.png)

**What happens after login**: the most used usernames, passwords and pairs, the first commands bots type
(`/bin/busybox BOTNET`, `uname -m`), and the share of each honeypot.
![Usernames, passwords and first commands after login](docs/img/kibana-credentials-commands.png)

**Brute-force alert rule**: checked every minute; first alert at 22:36 UTC with 45 failures in 5 minutes,
then 7 alerts over 1,288 runs.
![Kibana brute-force rule and its alerts](docs/img/kibana-alert-rule.png)

---

## Architecture at a glance

The overview at the top of this page shows the machines and how they connect; its numbers follow the
order it was built in, and the timeline gives the dates. Both nodes run the same decoys. The sensor keeps
nothing itself: its Logstash sends every event over TLS to the hive's Elasticsearch, so one Kibana shows
both regions. The firewall rules come from Terraform:

| Firewall rule | Traffic | Who |
|---|---|---|
| `allow-admin` | tcp 64295, 64297 | admin IP /32 only |
| `allow-decoys` | tcp + udp 1–64000 | the internet, when `expose_decoys = true` |
| `allow-sensor-to-hive` | tcp 64294 | sensor → hive, by network tag |
| `allow-bootstrap-ssh` | tcp 22 | only during installation, off by default |
| `allow-egress-web` | outbound 80, 443 | updates and image pulls |
| `deny-egress-all` | any other outbound | denied |

---

## How the sensor joins the hive

Three playbooks, run in order from the control node. Each one was run twice, and the second run
reported `changed=0`.

![How the sensor joins the hive, step by step](docs/img/sensor-join-flow.svg)

---

## Project structure

```
T-Pot_Honeynet-lab/
├─ terraform/
│  ├─ network.tf        VPC, hive subnet, hive static IP
│  ├─ firewall.tf       hive rules: admin, decoys, bootstrap SSH, egress allow/deny
│  ├─ compute.tf        hive VM (Debian 13 image, SSH keys in metadata)
│  ├─ sensor.tf         everything for the sensor: subnet, IP, VM, its firewall rules
│  ├─ variables.tf      every input, with safe defaults (decoys and bootstrap SSH off)
│  ├─ outputs.tf        IPs, web UI URL, ready-made SSH commands
│  ├─ backend.tf        remote state in Cloud Storage (bucket name in backend.hcl, not in git)
│  └─ .tflint.hcl       tflint with the Google ruleset
├─ ansible/
│  ├─ playbooks/
│  │  ├─ check_hive_cert.yml   read-only check of the hive's TLS certificate
│  │  ├─ fix_hive_cert.yml     reissue it with the right internal IP (see notes)
│  │  ├─ install_sensor.yml    install T-Pot in sensor mode, pinned to one commit
│  │  └─ join_sensor.yml       create the sensor's login on the hive and point it there
│  ├─ group_vars/all.yml       shared settings; the sensor password is generated, never stored in git
│  └─ inventory.example.yml
├─ scripts/
│  ├─ export_stats.py          Elasticsearch → stats.json, docs/stats.md, README block
│  ├─ lookup_hashes.py         Cowrie file hashes → MalwareBazaar (hash only, key from env)
│  └─ malware_table.py         MalwareBazaar results → docs/malware.md
├─ site/                       stats page (HTML, CSS, JS) for GitHub Pages
├─ exports/                    Kibana dashboards and visualizations (.ndjson)
├─ docs/                       stats, malware, build log, findings, test notes, images
├─ .github/workflows/ci.yml    CI: terraform, tflint, ansible-lint, gitleaks
├─ .pre-commit-config.yaml     local checks before each commit
├─ .gitleaks.toml              extra rule: a real admin IP must never be committed
└─ Makefile                    everyday commands, run `make` to list them
```

---

## Tech stack

| Layer | Technology |
|---|---|
| Cloud | Google Cloud: Compute Engine, VPC firewall, Cloud Storage |
| Infrastructure as code | Terraform 1.17 (google provider) · remote state in Cloud Storage |
| Configuration | Ansible (ansible-core 2.20) |
| Honeypots | T-Pot 24.04.1: Cowrie, Dionaea, Sentrypeer, Tanner, Honeytrap, RDPHoneypot and others |
| Detection and data | Suricata · P0f · Fatt · Logstash · Elasticsearch 9.3 · Kibana |
| Quality and security | pre-commit · gitleaks · tflint · ansible-lint · GitHub Actions |
| Stats | Python (standard library only) · GitHub Pages |

---

## Run it

**Requirements:** a Google Cloud project, `gcloud`, Terraform, Ansible and `make` on a Linux control node.

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars   # project, admin IP, keys
cp terraform/backend.hcl.example terraform/backend.hcl             # state bucket
terraform -chdir=terraform init -backend-config=backend.hcl

make plan && make apply          # network, firewall, both VMs
```

Install T-Pot on the hive with the [official installer](https://github.com/telekom-security/tpotce), then:

```bash
make fix-cert                    # reissue the hive certificate with its internal IP
make install-sensor              # T-Pot in sensor mode on the second VM
make join-sensor                 # connect it to the hive
```

**Every day:**
```bash
make status                      # are the VMs running?
make stop / make start           # stop paying for CPU when not needed
make myip && make update-ip      # home IP changed? update the admin rule
make ssh-hive / make ssh-sensor
make tunnel                      # then, in a second terminal: make stats
make lint                        # all local checks on every file
```

**Malware lookup** (needs a free MalwareBazaar Auth-Key; the hashes come from Elasticsearch):
```bash
read -rs MB_KEY && export MB_KEY
python3 scripts/lookup_hashes.py downloads.json > malwarebazaar.json
python3 scripts/malware_table.py malwarebazaar.json
```

**Tear down:** `terraform -chdir=terraform destroy`. The nodes were destroyed on 16 December 2026, right
after the final export. Before, `make status` shows both nodes running; after, Terraform reports all 17
resources destroyed:

![make status before teardown: both nodes running](docs/img/status-before.png)
![terraform destroy: 17 resources destroyed](docs/img/destroy-complete.png)

---

## Design decisions

- **Admin ports above the decoy range.** The decoys use 1–64000 and the admin ports are 64295 and 64297,
  so even a mistake in the decoy rule cannot expose them.
- **Secure by default.** Open decoys, bootstrap SSH and the sensor's decoys are all `false` in
  `variables.tf`. They are switched on in `terraform.tfvars`, a file that never reaches git.
- **Outbound traffic denied.** A honeypot that gets taken over should not be able to attack anyone else, so
  every outbound port is closed except 80/443, which T-Pot needs for updates.
- **Firewall by tags, not IP ranges.** The sensor-to-hive rule matches the `tpot-sensor` and `tpot-hive`
  network tags, so it keeps working if IPs change.
- **One file for the sensor.** Every sensor resource lives in `sensor.tf`, so the second node can be read,
  reviewed or removed in one place.
- **Installer pinned to a commit.** Only T-Pot's master branch has an unattended install mode, so the
  playbook clones one fixed commit instead of a moving branch.
- **Secrets never reach git.** gitleaks runs before every commit and in CI over the whole history, with a
  custom rule for the real admin IP.

---

## Notes from building it

- **The hive's certificate named the wrong IP.** T-Pot puts the first interface with a broadcast address in
  its certificate. Google Cloud gives VMs a /32 address with no broadcast, so it picked Docker's
  `172.17.0.1` and the sensor refused the TLS connection. `fix_hive_cert.yml` reissues it with the real
  internal IP and keeps a backup.
- **Port 25 was taken on the sensor.** Debian's mail server, exim4, already listened on port 25, where
  T-Pot's mail honeypot needs to be. The install playbook stops and disables it first.
- **T-Pot resets its own files.** On every start it rebuilds its password files and resets ownership and
  permissions of its data folder, so the join playbook only sets what T-Pot keeps.
- **The admin IP changes.** A home connection gets a new IP from time to time, and the admin rule has to
  follow it. `make myip` shows the difference and `make update-ip` updates the firewall in one step.

---

## Known limits

- **Outbound 80/443 is still open.** A compromised container could use those ports to reach the internet.
- **SSH access relies on an IP allowlist.** When the home IP changes, the firewall rule has to be updated
  (`make update-ip`) before the nodes can be reached again.
- **The hive is installed by hand.** Only the sensor is installed by Ansible.
- **Uneven running time.** The nodes ran in separate periods, so day-to-day numbers are not comparable.
- **Elasticsearch keeps 30 days.** T-Pot's default retention deletes older days; the exported stats keep the
  totals.

---

## Roadmap / Future work

- **Run the malware lookup inside the export**, so one command refreshes every number.
- **Egress hardening**: close 80/443 outside install windows, or log every outbound connection.
- **SSH through Google IAP** instead of an admin IP allowlist.
- **Pin pre-commit hooks and GitHub Actions to commit SHAs.**
- **Install the hive with Ansible too.**

---

## Docs map

- **README.md** (this file): overview, results, screens and how to run it.
- **[docs/stats.md](docs/stats.md)**: the full exported numbers, regenerated by `make stats`.
- **[docs/malware.md](docs/malware.md)**: every captured file and what MalwareBazaar knows about it.
- **[docs/logbook.md](docs/logbook.md)**: the build log, step by step.
- **[docs/findings.md](docs/findings.md)**: the attack analyses behind *Four attacks, decoded*.
- **[docs/tests-d1.md](docs/tests-d1.md)**: the controlled tests from Kali.

---

## License

Personal project, rows-w1z4rd.
