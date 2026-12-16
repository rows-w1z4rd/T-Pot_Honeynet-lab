#!/usr/bin/env python3
"""Export T-Pot stats from Elasticsearch: counts only, no IPs.

Needs the SSH tunnel to the hive (make tunnel), so that
Elasticsearch answers on 127.0.0.1:64298.
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

ES_URL = os.environ.get("ES_URL", "http://127.0.0.1:64298")
INDEX = "logstash-2*"

HONEYPOTS = {
    "Honeytrap": "Any port",
    "Cowrie": "SSH / Telnet",
    "Sentrypeer": "Phone calls (VoIP)",
    "RDPHoneypot": "Remote desktop",
    "Dionaea": "Windows file sharing / malware",
    "Tanner": "Websites and APIs",
    "H0neytr4p": "Websites and APIs",
    "Honeyaml": "Websites and APIs",
    "Wordpot": "Websites and APIs",
    "Adbhoney": "Devices",
    "Miniprint": "Devices",
    "Ipphoney": "Devices",
    "Ciscoasa": "Devices",
    "Redishoneypot": "Databases, mail, logins",
    "Mailoney": "Databases, mail, logins",
    "Heralding": "Databases, mail, logins",
    "ElasticPot": "Databases, mail, logins",
    "ConPot": "Industrial and medical",
    "Dicompot": "Industrial and medical",
    "Medpot": "Industrial and medical",
}

NETWORK_TOOLS = ["Suricata", "P0f", "Fatt"]

IGNORED = ["NGINX", "ssh-rsa", "ssh-ed25519"]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(ROOT, "site", "stats.json")
OUT_MD = os.path.join(ROOT, "docs", "stats.md")
README = os.path.join(ROOT, "README.md")

NODE_REGIONS = {
    "tpot-hive": "europe-west1 (Belgium)",
    "tpot-sensor": "us-east1 (South Carolina)",
}


def search(body):
    """Send one search to Elasticsearch and return the answer as a dict."""
    req = urllib.request.Request(
        f"{ES_URL}/{INDEX}/_search",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def fetch():
    """Run the two queries; return type counts, the total of all events, honeypot results."""
    all_types = search({
        "size": 0,
        "track_total_hits": True,
        "aggs": {"by_type": {"terms": {"field": "type.keyword", "size": 100}}},
    })

    honeypots = search({
        "size": 0,
        "query": {"terms": {"type.keyword": list(HONEYPOTS)}},
        "aggs": {
            "per_day": {
                "date_histogram": {
                    "field": "@timestamp",
                    "calendar_interval": "day",
                    "min_doc_count": 1,
                },
                "aggs": {
                    "by_node": {
                        "terms": {"field": "t-pot_hostname.keyword"},
                        "aggs": {
                            "by_type": {"terms": {"field": "type.keyword", "size": 30}},
                        },
                    },
                },
            },
            "top_countries": {
                "terms": {"field": "geoip.country_name.keyword", "size": 10, "shard_size": 500},
            },
            "top_ports": {
                "terms": {"field": "dest_port", "size": 10, "shard_size": 500},
            },
            "country_count": {"cardinality": {"field": "geoip.country_name.keyword"}},
            "top_networks": {
                "terms": {"field": "geoip.as_org.keyword", "size": 10, "shard_size": 500},
            },
            "network_count": {"cardinality": {"field": "geoip.as_org.keyword"}},
        },
    })
    return (all_types["aggregations"], all_types["hits"]["total"]["value"],
            honeypots["aggregations"])


def build_stats(raw_types, all_events, raw_hp):
    """Turn the raw Elasticsearch answers into one small, clean dict."""
    type_counts = {b["key"]: b["doc_count"] for b in raw_types["by_type"]["buckets"]}

    known = set(HONEYPOTS) | set(NETWORK_TOOLS) | set(IGNORED)
    unknown = [t for t in type_counts if t not in known]
    if unknown:
        print(f"WARNING: unknown types, not counted: {unknown}", file=sys.stderr)

    categories = {}
    for name, category in HONEYPOTS.items():
        categories[category] = categories.get(category, 0) + type_counts.get(name, 0)

    days = []
    nodes = {}
    for day in raw_hp["per_day"]["buckets"]:
        date = day["key_as_string"][:10]
        day_row = {"date": date}
        for node in day["by_node"]["buckets"]:
            name = node["key"]
            day_row[name] = node["doc_count"]
            info = nodes.setdefault(name, {
                "first_day": date, "last_day": date,
                "days": 0, "events": 0, "categories": {},
            })
            info["last_day"] = date
            info["days"] += 1
            info["events"] += node["doc_count"]
            for t in node["by_type"]["buckets"]:
                cat = HONEYPOTS[t["key"]]
                info["categories"][cat] = info["categories"].get(cat, 0) + t["doc_count"]
        days.append(day_row)

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "honeypot_events": sum(categories.values()),
        "all_events": all_events,
        "all_types": type_counts,
        "network_detections": {t: type_counts.get(t, 0) for t in NETWORK_TOOLS},
        "country_count": raw_hp["country_count"]["value"],
        "network_count": raw_hp["network_count"]["value"],
        "categories": categories,
        "days": days,
        "nodes": nodes,
        "top_countries": [
            {"name": b["key"], "events": b["doc_count"]}
            for b in raw_hp["top_countries"]["buckets"]
        ],
        "top_ports": [
            {"port": b["key"], "events": b["doc_count"]}
            for b in raw_hp["top_ports"]["buckets"]
        ],
        "top_networks": [
            {"name": b["key"], "events": b["doc_count"]}
            for b in raw_hp["top_networks"]["buckets"]
        ],
    }


def table(header, rows):
    """Build a Markdown table: header is a list, rows is a list of lists."""
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in rows:
        out.append("| " + " | ".join(str(c) for c in row) + " |")
    return out


def group_of(type_name):
    """Which group a T-Pot event type is counted in."""
    if type_name in HONEYPOTS:
        return "honeypot"
    if type_name in NETWORK_TOOLS:
        return "network detection"
    return "left out"


def write_markdown(stats):
    """Write docs/stats.md: summary, nodes, per-day chart and tables."""
    nodes = stats["nodes"]
    hive_cats = nodes.get("tpot-hive", {}).get("categories", {})
    sensor_cats = nodes.get("tpot-sensor", {}).get("categories", {})
    days = stats["days"]

    md = [
        "# Honeynet stats",
        "",
        f"Last export: {stats['generated_at']} (`make stats`). Counts only, no IP addresses.",
        "",
        "## Summary",
        "",
    ]
    rows = [["Honeypot events", f"{stats['honeypot_events']:,}"]]
    for tool, n in stats["network_detections"].items():
        rows.append([f"Network detections: {tool}", f"{n:,}"])
    rows.append(["All events", f"{stats['all_events']:,}"])
    rows.append(["Countries", stats["country_count"]])
    rows.append(["Networks (AS owners)", stats["network_count"]])
    md += table(["What", "Count"], rows)

    md += ["", "## Nodes", ""]
    md += table(["Node", "Region", "First day", "Last day", "Days", "Honeypot events"], [
        [name, NODE_REGIONS.get(name, "?"), n["first_day"], n["last_day"], n["days"],
         f"{n['events']:,}"]
        for name, n in nodes.items()
    ])

    labels = ", ".join('"' + d["date"][5:] + '"' for d in days)
    totals = ", ".join(str(d.get("tpot-hive", 0) + d.get("tpot-sensor", 0)) for d in days)
    md += [
        "",
        "## Honeypot events per day (UTC)",
        "",
        "```mermaid",
        "xychart-beta",
        f"    x-axis [{labels}]",
        '    y-axis "Events"',
        f"    bar [{totals}]",
        "```",
        "",
    ]
    md += table(["Date", "Hive", "Sensor"], [
        [d["date"], f"{d.get('tpot-hive', 0):,}", f"{d.get('tpot-sensor', 0):,}"]
        for d in days
    ])

    md += ["", "## Honeypot events by category", ""]
    md += table(["Category", "Total", "Hive", "Sensor"], [
        [cat, f"{n:,}", f"{hive_cats.get(cat, 0):,}", f"{sensor_cats.get(cat, 0):,}"]
        for cat, n in sorted(stats["categories"].items(), key=lambda kv: kv[1], reverse=True)
    ])

    md += ["", "## Top 10 countries", ""]
    md += table(["Country", "Events"], [
        [c["name"], f"{c['events']:,}"] for c in stats["top_countries"]
    ])

    md += ["", "## Top 10 ports", ""]
    md += table(["Port", "Events"], [
        [p["port"], f"{p['events']:,}"] for p in stats["top_ports"]
    ])

    md += ["", f"## Top 10 networks ({stats['network_count']} in total)", ""]
    md += table(["Network (AS owner)", "Events"], [
        [n["name"], f"{n['events']:,}"] for n in stats["top_networks"]
    ])

    md += ["", f"## All event types ({stats['all_events']:,} events)", ""]
    md += table(["Type", "Events", "Counted as"], [
        [t, f"{n:,}", group_of(t)]
        for t, n in sorted(stats["all_types"].items(), key=lambda kv: kv[1], reverse=True)
    ])

    md += [
        "",
        "## Notes",
        "",
        f"- Honeypot events: attackers talking to the {len(HONEYPOTS)} decoys.",
        "- Network detections (Suricata IDS, P0f OS guessing, Fatt fingerprints) log every"
        " connection, not only attacks, so they are counted apart.",
        "- Left out: T-Pot's own web server logs (NGINX) and a few malformed events.",
        "- Country and network = who the IP address is registered to, not where the attacker is.",
        "- Top ports only count events that have a port field.",
        "- Missing days = the VMs were stopped.",
    ]

    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    with open(OUT_MD, "w") as f:
        f.write("\n".join(md) + "\n")


def update_readme(stats):
    """Refresh the numbers between the STATS markers in README.md."""
    start, end = "<!-- STATS:START -->", "<!-- STATS:END -->"
    try:
        with open(README) as f:
            text = f.read()
    except FileNotFoundError:
        print("No README.md yet, skipped", file=sys.stderr)
        return
    if start not in text or end not in text:
        print("README.md has no STATS markers, skipped", file=sys.stderr)
        return

    rows = [
        ["Honeypot events", f"{stats['honeypot_events']:,}"],
        ["Network detections", f"{sum(stats['network_detections'].values()):,}"],
        ["All events in Elasticsearch", f"{stats['all_events']:,}"],
        ["Countries", stats["country_count"]],
        ["Networks (AS owners)", stats["network_count"]],
    ]
    for name, n in stats["nodes"].items():
        period = f"{name}: {n['first_day']} to {n['last_day']} ({n['days']} days)"
        rows.append([period, f"{n['events']:,}"])
    block = table(["What", "Count"], rows) + [
        "",
        f"Last export: {stats['generated_at']}. "
        "Full tables and chart: [docs/stats.md](docs/stats.md)",
    ]

    before = text.split(start)[0]
    after = text.split(end)[1]
    with open(README, "w") as f:
        f.write(before + start + "\n" + "\n".join(block) + "\n" + end + after)


if __name__ == "__main__":
    stats = build_stats(*fetch())
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(stats, f, indent=2)
        f.write("\n")
    print(f"Wrote {OUT_JSON}: {stats['honeypot_events']:,} honeypot events, "
          f"{stats['all_events']:,} events in total")
    write_markdown(stats)
    update_readme(stats)
    print(f"Wrote {OUT_MD}")
