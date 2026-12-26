"""Posts one useful thing a weekday on Bluesky: open EU tenders from TED, or one of the guides. No packages.

python bot/post.py          post today's text (needs BLUESKY_HANDLE and BLUESKY_APP_PASSWORD)
python bot/post.py --dry    print the texts for the next 10 weekdays, post nothing
To stop it: add a file named bot/STOP, or turn the workflow off under Actions.
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "code"))
from tenders import search  # noqa: E402

PDS = "https://bsky.social/xrpc/"
APIFY = "https://apify.com/rasmus_hovgaard/"
GUIDES = "https://github.com/rasmusbusinessmail-spec/public-data-guides/blob/main/"
BIO = f"Automated account: open public tenders in Europe, from TED. Made with help from AI. I also sell a paid tool for searching TED: {APIFY}ted-tenders-api"
TENDERS = [  # what, CPV code, where, country codes
    ("IT service", "72000000", "Germany", ["DEU"]),
    ("construction", "45000000", "the Nordics", ["DNK", "SWE", "NOR", "FIN"]),
    ("cleaning", "90910000", "France", ["FRA"]),
    ("software", "48000000", "the Netherlands and Belgium", ["NLD", "BEL"]),
    ("consulting", "79400000", "Spain and Portugal", ["ESP", "PRT"]),
    ("IT service", "72000000", "Denmark and Sweden", ["DNK", "SWE"]),
    ("medical equipment", "33100000", "Italy", ["ITA"]),
    ("engineering", "71300000", "Poland", ["POL"]),
]
FRIDAY = [
    ("Five details to know before you trust a search in the TED tenders API, with a free Python script.", "5-ted-tenders-api.md", "ted-tenders-api"),
    ("\"Google\" is not in the UK register of licensed visa sponsors. \"Google UK Limited\" is. Why company lists do not match the register, with a free script.", "4-check-uk-visa-sponsors-in-bulk.md", "uk-visa-sponsorship-checker"),
    ("Greenhouse, Lever and Ashby all have public job feeds. How to read them with one free script, and what goes wrong.", "1-greenhouse-lever-ashby-jobs-api.md", "greenhouse-lever-ashby-jobs-api"),
    ("Do not run OCR on every page of a PDF. How to find the scanned pages first, with a free script.", "3-scanned-pdf-to-text.md", "pdf-to-text-ocr"),
]


def cut(s, n):
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def text_for(day):
    """The text and its links as (words in the text, address). None when there is nothing to post."""
    week = day.toordinal() // 7
    if day.weekday() == 4:
        words, guide, tool = FRIDAY[week % len(FRIDAY)]
        return f"{words}\n\nRead the guide\nMy paid tool for whole lists\n\nAutomated post.", [("Read the guide", GUIDES + guide), ("My paid tool for whole lists", APIFY + tool)]
    what, cpv, where, countries = TENDERS[(week * 4 + day.weekday()) % len(TENDERS)]
    since, later = day - timedelta(days=7), (day + timedelta(days=10)).isoformat()
    found = search(f"form-type = competition AND classification-cpv = {cpv} AND buyer-country IN ({' '.join(countries)}) AND publication-date >= {since:%Y%m%d} AND deadline-receipt-tender-date-lot > {day:%Y%m%d}")
    for n in found["notices"]:
        deadline = min((d[:10] for d in n["deadline-receipt-tender-date-lot"] if d[:10] > day.isoformat()), default="")
        if deadline > later:
            title = n["notice-title"].get("eng") or next(iter(n["notice-title"].values()))
            s, are = ("", "is") if found["totalNoticeCount"] == 1 else ("s", "are")
            text = f"{found['totalNoticeCount']} {what} tender{s} in {where} from the last 7 days {are} still open.\n\nOne of them: {cut(title, 130)}\nDeadline: {deadline}\n\nSee it on TED\n\nAutomated post."
            return text, [("See it on TED", f"https://ted.europa.eu/en/notice/-/detail/{n['publication-number']}")]
    return None


def call(name, token=None, body=None):
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})}
    with urllib.request.urlopen(urllib.request.Request(PDS + name, body and json.dumps(body).encode(), headers), timeout=60) as r:
        return json.load(r)


def record(text, links):
    facets = []
    for words, uri in links:
        start = text.encode().index(words.encode())  # Bluesky counts bytes, not letters
        facets.append({"index": {"byteStart": start, "byteEnd": start + len(words.encode())}, "features": [{"$type": "app.bsky.richtext.facet#link", "uri": uri}]})
    return {"$type": "app.bsky.feed.post", "text": text, "facets": facets, "langs": ["en"], "createdAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}


def main():
    today = date.today()
    if "--dry" in sys.argv:
        for day in [d for d in (today + timedelta(days=i) for i in range(14)) if d.weekday() < 5]:
            text, links = text_for(day) or ("(nothing to post)", [])
            assert len(text) <= 300 and len(record(text, links)["facets"]) == len(links), day
            print(f"--- {day:%a %d %b}, {len(text)} characters\n{text}\n{[u for _, u in links]}\n")
        return
    handle, password = os.environ.get("BLUESKY_HANDLE", "").strip().lstrip("@"), os.environ.get("BLUESKY_APP_PASSWORD", "").strip()
    if (HERE / "STOP").exists() or not (handle and password):
        return print("Not posting: bot/STOP exists, or the two Bluesky secrets are not set.")
    me = call("com.atproto.server.createSession", body={"identifier": handle, "password": password})
    repo, token = me["did"], me["accessJwt"]
    profile = (call(f"com.atproto.repo.listRecords?repo={repo}&collection=app.bsky.actor.profile&limit=1", token)["records"] or [{"value": {}}])[0]["value"]
    if not (profile.get("description") and profile.get("displayName")):  # The account must say that it is automated before the first post
        call("com.atproto.repo.putRecord", token, {"repo": repo, "collection": "app.bsky.actor.profile", "rkey": "self", "record": {**profile, "$type": "app.bsky.actor.profile", "displayName": profile.get("displayName") or "EU Tenders Daily", "description": profile.get("description") or BIO}})
    last = call(f"com.atproto.repo.listRecords?repo={repo}&collection=app.bsky.feed.post&limit=1", token)["records"]
    if last and last[0]["value"]["createdAt"][:10] == datetime.now(timezone.utc).date().isoformat():
        return print("Already posted today.")
    if not (post := text_for(today)):
        return print("Nothing to post today.")
    print(call("com.atproto.repo.createRecord", token, {"repo": repo, "collection": "app.bsky.feed.post", "record": record(*post)})["uri"])


if __name__ == "__main__":
    main()
