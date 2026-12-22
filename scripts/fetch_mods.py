#!/usr/bin/env python3
import json
import urllib.request
import urllib.parse
from pathlib import Path

API = "https://api.modrinth.com/v2/search"
OUT = Path("down/data.json")

def fetch_top_mods(limit=50):
    params = urllib.parse.urlencode({
        "limit": limit,
        "index": "downloads",
        "facets": '[["project_type:mod"]]'
    })
    req = urllib.request.Request(
        f"{API}?{params}",
        headers={"User-Agent": "AghaBanafshi/1.0 (github.com/AghaBanafshii)"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())

    mods = []
    for hit in data.get("hits", []):
        mods.append({
            "title": hit.get("title", ""),
            "description": hit.get("description", ""),
            "slug": hit.get("slug", ""),
            "downloads": hit.get("downloads", 0),
            "follows": hit.get("follows", 0),
            "icon_url": hit.get("icon_url", ""),
            "project_id": hit.get("project_id", ""),
            "author": hit.get("author", ""),
            "categories": hit.get("categories", []),
            "versions": hit.get("versions", []),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(mods, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅ {len(mods)} مود نوشته شد در {OUT}")

if __name__ == "__main__":
    fetch_top_mods(50)
