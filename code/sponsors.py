"""Check company names against the UK register of licensed sponsors. Python 3.9+, no packages."""
import csv
import io
import json
import re
import sys
import urllib.request
from collections import defaultdict

PAGE = "https://www.gov.uk/api/content/government/publications/register-of-licensed-sponsors-workers"


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def key(name):
    name = re.sub(r"[^\w\s]", "", name.lower().replace("&", " and "))
    return " ".join(re.sub(r"\blimited\b", "ltd", name).split())


def register():
    files = json.loads(get(PAGE))["details"]["attachments"]
    url = next(f["url"] for f in files if f.get("url", "").endswith(".csv"))
    return list(csv.DictReader(io.StringIO(get(url).decode("utf-8-sig"))))


if __name__ == "__main__":
    sponsors = defaultdict(set)
    for r in register():
        # A name can hold a trading name after "T/A", so both parts can be looked up
        for part in re.split(r"\s+t/a\s+", r["Organisation Name"], flags=re.I):
            sponsors[key(part)].add(r["Route"])
    for name in sys.argv[1:] or ["Monzo Bank Limited", "Deloitte LLP", "Google"]:
        routes = sponsors.get(key(name))
        print(name, "->", ", ".join(sorted(routes)) if routes else "not found under this name")
