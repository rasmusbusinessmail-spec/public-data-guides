"""Runs the whole post against a fake Bluesky. python bot/test_post.py"""
import os
from datetime import datetime, timezone

import post

os.environ.update(BLUESKY_HANDLE="@me.bsky.social", BLUESKY_APP_PASSWORD="x")
sent, posts = [], []


def fake(name, token=None, body=None):
    if name.startswith("com.atproto.server"):
        assert body["identifier"] == "me.bsky.social"
        return {"did": "did:x", "accessJwt": "t"}
    if "listRecords" in name:
        return {"records": posts if "feed.post" in name else [{"value": b["record"]} for b in sent if b["collection"] == "app.bsky.actor.profile"]}
    sent.append(body)
    return {"uri": "at://ok"}


post.call = fake
post.text_for = lambda day: ("Köln – Straße\nSee it on TED", [("See it on TED", "https://ted.europa.eu/")])
post.main()
bio, rec = sent
i = rec["record"]["facets"][0]["index"]
assert bio["record"]["description"].startswith("Automated account") and len(post.BIO) <= 256
assert rec["record"]["text"].encode()[i["byteStart"]:i["byteEnd"]] == b"See it on TED"
posts.append({"value": {"createdAt": datetime.now(timezone.utc).isoformat()}})
post.main()
assert len(sent) == 2, "posted twice on one day"
print("ok")
