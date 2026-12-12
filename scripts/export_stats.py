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
    """Run the two queries and return their 'aggregations' parts."""
    all_types = search({
        "size": 0,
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
        },
    })
    return all_types["aggregations"], honeypots["aggregations"]


def build_stats(raw_types, raw_hp):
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
        "network_detections": {t: type_counts.get(t, 0) for t in NETWORK_TOOLS},
        "country_count": raw_hp["country_count"]["value"],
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
    }


if __name__ == "__main__":
    stats = build_stats(*fetch())
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(stats, f, indent=2)
        f.write("\n")
    print(f"Wrote {OUT_JSON}: {stats['honeypot_events']:,} honeypot events")
