# Honeynet stats

Last export: 2026-12-16 04:25 UTC (`make stats`). Counts only, no IP addresses.

## Summary

| What | Count |
|---|---|
| Honeypot events | 1,882,824 |
| Network detections: Suricata | 7,131,565 |
| Network detections: P0f | 6,844,621 |
| Network detections: Fatt | 415,738 |
| All events | 16,294,759 |
| Countries | 117 |
| Networks (AS owners) | 996 |

## Nodes

| Node | Region | First day | Last day | Days | Honeypot events |
|---|---|---|---|---|---|
| tpot-hive | europe-west1 (Belgium) | 2026-11-24 | 2026-12-16 | 13 | 1,604,901 |
| tpot-sensor | us-east1 (South Carolina) | 2026-12-09 | 2026-12-16 | 6 | 277,923 |

## Honeypot events per day (UTC)

```mermaid
xychart-beta
    x-axis ["11-24", "11-25", "11-26", "12-01", "12-06", "12-07", "12-08", "12-09", "12-12", "12-13", "12-14", "12-15", "12-16"]
    y-axis "Events"
    bar [75425, 124315, 110301, 2436, 308, 19545, 13997, 25902, 7990, 220247, 154144, 840084, 288130]
```

| Date | Hive | Sensor |
|---|---|---|
| 2026-11-24 | 75,425 | 0 |
| 2026-11-25 | 124,315 | 0 |
| 2026-11-26 | 110,301 | 0 |
| 2026-12-01 | 2,436 | 0 |
| 2026-12-06 | 308 | 0 |
| 2026-12-07 | 19,545 | 0 |
| 2026-12-08 | 13,997 | 0 |
| 2026-12-09 | 25,738 | 164 |
| 2026-12-12 | 1,557 | 6,433 |
| 2026-12-13 | 118,585 | 101,662 |
| 2026-12-14 | 94,653 | 59,491 |
| 2026-12-15 | 750,802 | 89,282 |
| 2026-12-16 | 267,239 | 20,891 |

## Honeypot events by category

| Category | Total | Hive | Sensor |
|---|---|---|---|
| Remote desktop | 1,101,207 | 1,013,793 | 87,414 |
| Any port | 273,056 | 196,804 | 76,252 |
| SSH / Telnet | 230,648 | 210,591 | 20,057 |
| Phone calls (VoIP) | 142,553 | 105,817 | 36,736 |
| Windows file sharing / malware | 76,721 | 55,747 | 20,974 |
| Websites and APIs | 38,457 | 10,076 | 28,381 |
| Databases, mail, logins | 13,178 | 7,120 | 6,058 |
| Devices | 4,916 | 3,607 | 1,309 |
| Industrial and medical | 2,088 | 1,346 | 742 |

## Top 10 countries

| Country | Events |
|---|---|
| Germany | 980,767 |
| Bulgaria | 257,978 |
| United States | 189,417 |
| China | 89,247 |
| United Kingdom | 74,996 |
| Philippines | 39,406 |
| Romania | 32,239 |
| France | 23,267 |
| Belgium | 20,305 |
| Singapore | 15,130 |

## Top 10 ports

| Port | Events |
|---|---|
| 3389 | 1,101,207 |
| 5060 | 142,553 |
| 445 | 67,430 |
| 22 | 39,914 |
| 80 | 32,592 |
| 5900 | 9,431 |
| 23 | 4,555 |
| 443 | 4,438 |
| 1723 | 3,719 |
| 3306 | 2,438 |

## Top 10 networks (996 in total)

| Network (AS owner) | Events |
|---|---|
| MEVSPACE sp. z o.o. | 1,103,788 |
| Google LLC | 91,421 |
| IONOS SE | 88,419 |
| Banatsync Srl | 69,144 |
| Hydra Communications Ltd | 49,820 |
| China Mobile Communications Group Co., Ltd. | 47,206 |
| Chinanet | 30,875 |
| Husam A. H. Hijazi | 28,087 |
| DigitalOcean, LLC | 27,435 |
| SS-Net | 26,163 |

## All event types (16,294,759 events)

| Type | Events | Counted as |
|---|---|---|
| Suricata | 7,131,565 | network detection |
| P0f | 6,844,621 | network detection |
| RDPHoneypot | 1,101,207 | honeypot |
| Fatt | 415,738 | network detection |
| Honeytrap | 273,056 | honeypot |
| Cowrie | 230,648 | honeypot |
| Sentrypeer | 142,553 | honeypot |
| Dionaea | 76,721 | honeypot |
| Tanner | 32,465 | honeypot |
| NGINX | 19,993 | left out |
| Heralding | 9,518 | honeypot |
| H0neytr4p | 4,811 | honeypot |
| Ciscoasa | 2,566 | honeypot |
| Redishoneypot | 1,829 | honeypot |
| ConPot | 1,807 | honeypot |
| Adbhoney | 1,714 | honeypot |
| Honeyaml | 1,130 | honeypot |
| Mailoney | 1,017 | honeypot |
| ElasticPot | 814 | honeypot |
| Miniprint | 451 | honeypot |
| Dicompot | 263 | honeypot |
| Ipphoney | 185 | honeypot |
| Wordpot | 51 | honeypot |
| Medpot | 18 | honeypot |
| ssh-rsa | 16 | left out |
| ssh-ed25519 | 2 | left out |

## Notes

- Honeypot events: attackers talking to the 20 decoys.
- Network detections (Suricata IDS, P0f OS guessing, Fatt fingerprints) log every connection, not only attacks, so they are counted apart.
- Left out: T-Pot's own web server logs (NGINX) and a few malformed events.
- Country and network = who the IP address is registered to, not where the attacker is.
- Top ports only count events that have a port field.
- Missing days = the VMs were stopped.
