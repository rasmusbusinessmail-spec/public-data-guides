"""Open jobs from Greenhouse, Lever and Ashby in one list. Python 3.9+, no packages."""
import json
import sys
import urllib.error
import urllib.request

URLS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs",
    "lever": "https://api.lever.co/v0/postings/{}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{}",
}


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "jobs-guide"}), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def row(ats, j):
    if ats == "greenhouse":
        return j["title"], (j.get("location") or {}).get("name"), j.get("first_published"), j["absolute_url"]
    if ats == "lever":
        return j["text"], (j.get("categories") or {}).get("location"), j.get("createdAt"), j["hostedUrl"]
    return j["title"], j.get("location"), j.get("publishedAt"), j["jobUrl"]


def jobs(slug):
    for ats, url in URLS.items():
        data = get(url.format(slug))
        if data is None:
            continue
        for j in data if ats == "lever" else data["jobs"]:
            yield (ats, slug, *row(ats, j))


if __name__ == "__main__":
    for slug in sys.argv[1:] or ["stripe", "ramp"]:
        found = list(jobs(slug))
        print(slug, len(found), "jobs")
        for j in found[:3]:
            print("  ", *j, sep=" | ")
