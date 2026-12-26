"""Open EU tenders for one CPV code, from the official TED search API. Python 3.9+, no packages."""
import json
import sys
import urllib.request
from datetime import date, timedelta

API = "https://api.ted.europa.eu/v3/notices/search"


def search(query, limit=100):
    body = {"query": query, "fields": ["publication-number", "notice-title", "buyer-name", "buyer-country", "deadline-receipt-tender-date-lot"], "limit": limit}
    req = urllib.request.Request(API, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


if __name__ == "__main__":
    cpv, country = (sys.argv[1:] + ["72000000", "DNK"][len(sys.argv) - 1:])[:2]
    since = date.today() - timedelta(days=60)
    query = f"form-type = competition AND classification-cpv = {cpv} AND buyer-country = {country} AND publication-date > {since:%Y%m%d} AND deadline-receipt-tender-date-lot > {date.today():%Y%m%d}"
    data = search(query, 5)
    print(data["totalNoticeCount"], "open tenders")
    for n in data["notices"]:
        title = n["notice-title"]
        # One notice can hold many lots. Show the next deadline that has not passed, not the first in the list
        deadline = min(d[:10] for d in n["deadline-receipt-tender-date-lot"] if d[:10] > date.today().isoformat())
        print(n["publication-number"], deadline, title.get("eng") or next(iter(title.values())), sep=" | ")
