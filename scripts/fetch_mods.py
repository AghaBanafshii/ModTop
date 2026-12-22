#!/usr/bin/env python3
import json
import urllib.request
import urllib.parse
from pathlib import Path

API = "https://api.modrinth.com/v2"
OUT = Path("down/data.json")
MODS_DIR = Path("down/mods")
MC_VERSION = "1.21.4"   # ← نسخه ماینکرفت مورد نظر

def fetch_json(url, timeout=30):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "AghaBanafshi/1.0 (github.com/AghaBanafshii)"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def download_file(url, dest, timeout=120):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "AghaBanafshi/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        with open(dest, "wb") as f:
            while True:
                chunk = r.read(65536)
                if not chunk:
                    break
                f.write(chunk)
    return dest

def download_mod_jar(project_id, mods_dir):
    """دانلود آخرین نسخه سازگار مود به صورت .jar"""
    try:
        versions = fetch_json(f"{API}/project/{project_id}/version")
        matched = [v for v in versions if MC_VERSION in v.get("game_versions", [])]
        if not matched:
            return None
        chosen = matched[0]
        for f in chosen.get("files", []):
            if f["filename"].endswith(".jar"):
                dest = Path(mods_dir) / f["filename"]
                if not dest.exists():
                    download_file(f["url"], dest)
                return f["filename"]
    except Exception as e:
        print(f"⚠️ jar دانلود نشد برای {project_id}: {e}")
    return None

def fetch_top_mods(limit=50):
    params = urllib.parse.urlencode({
        "limit": limit,
        "index": "downloads",
        "facets": '[["project_type:mod"]]'
    })
    data = fetch_json(f"{API}/search?{params}")

    mods = []
    for hit in data.get("hits", []):
        mod = {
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
            "jar_file": None,
        }
        jar = download_mod_jar(mod["project_id"], MODS_DIR)
        if jar:
            mod["jar_file"] = jar
            print(f"✅ {mod['title']} → {jar}")
        else:
            print(f"⚠️ {mod['title']} → jar پیدا نشد")
        mods.append(mod)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(mods, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅ {len(mods)} مود نوشته شد در {OUT}")

if __name__ == "__main__":
    fetch_top_mods(50)
