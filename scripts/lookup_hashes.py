#!/usr/bin/env python3
"""Look up Cowrie download hashes on MalwareBazaar. Only the SHA-256 is sent.

Usage: python3 scripts/lookup_hashes.py downloads.json > malwarebazaar.json
Needs the MB_KEY environment variable (your MalwareBazaar Auth-Key).
"""

import collections
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://mb-api.abuse.ch/api/v1/"


def lookup(sha256, key):
    """Ask MalwareBazaar what it knows about one hash."""
    data = urllib.parse.urlencode({"query": "get_info", "hash": sha256}).encode()
    req = urllib.request.Request(API, data=data, headers={"Auth-Key": key})
    with urllib.request.urlopen(req, timeout=30) as resp:
        answer = json.load(resp)
    if answer.get("query_status") != "ok":
        return {"found": False, "status": answer.get("query_status")}
    d = answer["data"][0]
    return {
        "found": True,
        "family": d.get("signature"),
        "file_type": d.get("file_type"),
        "first_seen": d.get("first_seen"),
        "tags": d.get("tags") or [],
    }


def main():
    key = os.environ.get("MB_KEY")
    if not key:
        sys.exit("Set MB_KEY first (your MalwareBazaar Auth-Key).")
    hits = json.load(open(sys.argv[1]))["hits"]["hits"]
    counts = collections.Counter(h["_source"].get("shasum") for h in hits)
    results = []
    for sha, seen in counts.most_common():
        if not sha:
            continue
        results.append({"sha256": sha, "seen": seen, **lookup(sha, key)})
        time.sleep(1)
    json.dump(results, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
