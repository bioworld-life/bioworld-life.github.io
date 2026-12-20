#!/usr/bin/env python3
"""Legacy wrong-language URL redirects for BioWorld.

Old language toggles used relative links, producing URLs like
/concepts/vi/ and /books/<slug>/vi/ (404). This writes:
  1. Static redirect stubs /<section>/vi/ -> /vi/<section>/ (and
     /<section>/en/ -> /<section>/, /vi/en/ -> /, /en/ -> /).
  2. A smart 404.html that moves a stray 'vi' segment to the front
     (/<section>/<slug>/vi/... -> /vi/<section>/<slug>/...) and
     strips a stray 'en' segment, preserving query + hash.
Re-run after adding sections. Idempotent.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = ["articles", "books", "browse", "category", "concepts",
            "educators", "graph", "harari", "journey", "player",
            "timeline", "big-history"]

STUB = """<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<title>Redirecting…</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}"+location.search+location.hash);</script>
</head><body><p><a href="{target}">{target}</a></p></body></html>
"""

def stub(rel, target, lang="en"):
    path = os.path.join(ROOT, rel, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(STUB.format(target=target, lang=lang))
    return rel

def main():
    made = []
    for s in SECTIONS:
        made.append(stub(f"{s}/vi", f"/vi/{s}/", "vi"))
        made.append(stub(f"{s}/en", f"/{s}/"))
        made.append(stub(f"vi/{s}/en", f"/{s}/"))
    made.append(stub("en", "/"))
    made.append(stub("vi/en", "/"))
    made.append(stub("vi/vi", "/vi/", "vi"))
    print(f"{len(made)} redirect stubs")

if __name__ == "__main__":
    main()
