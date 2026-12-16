# Honeynet stats

Last export: 2026-12-16 01:44 UTC (`make stats`). Counts only, no IP addresses.

## Summary

| What | Count |
|---|---|
| Honeypot events | 1,714,539 |
| Network detections: Suricata | 6,394,241 |
| Network detections: P0f | 6,351,326 |
| Network detections: Fatt | 356,305 |
| Countries | 117 |

## Nodes

| Node | Region | First day | Last day | Days | Honeypot events |
|---|---|---|---|---|---|
| tpot-hive | europe-west1 (Belgium) | 2026-11-24 | 2026-12-16 | 13 | 1,448,810 |
| tpot-sensor | us-east1 (South Carolina) | 2026-12-09 | 2026-12-16 | 6 | 265,729 |

## Honeypot events per day (UTC)

```mermaid
xychart-beta
    x-axis ["11-24", "11-25", "11-26", "12-01", "12-06", "12-07", "12-08", "12-09", "12-12", "12-13", "12-14", "12-15", "12-16"]
    y-axis "Events"
    bar [75425, 124315, 110301, 2436, 308, 19545, 13997, 25902, 7990, 220247, 154144, 840084, 119845]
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
| 2026-12-16 | 111,148 | 8,697 |

## Honeypot events by category

| Category | Total | Hive | Sensor |
|---|---|---|---|
| Any port | 264,947 | 193,934 | 71,013 |
| SSH / Telnet | 222,855 | 203,823 | 19,032 |
| Phone calls (VoIP) | 140,315 | 104,692 | 35,623 |
| Remote desktop | 955,425 | 869,069 | 86,356 |
| Windows file sharing / malware | 73,221 | 55,627 | 17,594 |
| Websites and APIs | 38,220 | 9,980 | 28,240 |
| Devices | 4,768 | 3,482 | 1,286 |
| Databases, mail, logins | 12,777 | 6,913 | 5,864 |
| Industrial and medical | 2,011 | 1,290 | 721 |

## Top 10 countries

| Country | Events |
|---|---|
| Germany | 836,708 |
| Bulgaria | 254,181 |
| United States | 184,896 |
| China | 83,417 |
| United Kingdom | 72,007 |
| Philippines | 39,355 |
| Romania | 32,101 |
| France | 22,960 |
| Belgium | 19,261 |
| Singapore | 15,065 |

## Top 10 ports

| Port | Events |
|---|---|
| 3389 | 955,425 |
| 5060 | 140,315 |
| 445 | 64,106 |
| 22 | 38,486 |
| 80 | 32,509 |
| 5900 | 9,141 |
| 23 | 4,440 |
| 443 | 4,314 |
| 1723 | 3,630 |
| 3306 | 2,426 |

## Notes

- Honeypot events: attackers talking to the 20 decoys.
- Network detections (Suricata IDS, P0f OS guessing, Fatt fingerprints) log every connection, not only attacks, so they are counted apart.
- Left out: T-Pot's own web server logs (NGINX) and a few malformed events.
- Country = where the IP address is registered, not where the attacker is.
- Top ports only count events that have a port field.
- Missing days = the VMs were stopped.
