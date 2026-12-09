#!/usr/bin/env python3
"""Rebuild apps.json (AltStore / SideStore / LiveContainer source) from the GitHub
releases of the apps listed in config.json.

Every published release (not draft, not pre-release) that has an .ipa asset becomes
a version. Bundle ID, version, build, minimum iOS, privacy strings and entitlements
are read from the .ipa itself, so the source always matches the real app.
Already known .ipa files are not downloaded again.

Usage: python3 scripts/update.py    (GITHUB_TOKEN optional, avoids rate limits)
"""
import json
import os
import re
import struct
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from ipa_info import ipa_info  # noqa: E402

TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
MAX_VERSIONS = 15
MAX_NEWS = 12


def get(url, api=False):
    headers = {"User-Agent": "anonymousdev-1-source"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if TOKEN:
            headers["Authorization"] = "Bearer " + TOKEN
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
        return r.read()


def png_size(url, cache):
    if url in cache:
        return cache[url]
    head = get(url)[:24]
    w, h = struct.unpack(">II", head[16:24])
    cache[url] = (w, h)
    return w, h


def clean_notes(body):
    lines = []
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        if "ko-fi.com/img" in line or line.strip().startswith("!["):
            continue
        lines.append(line)
    text = "\n".join(lines).strip()
    return re.sub(r"\n{3,}", "\n\n", text)


def main():
    config = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    out_path = os.path.join(ROOT, "apps.json")
    cache_path = os.path.join(ROOT, "scripts", "cache.json")
    known = {}  # downloadURL -> info read from the .ipa (+ its size)
    if os.path.exists(cache_path):
        known = json.load(open(cache_path, encoding="utf-8"))
    sizes = {}

    apps, news = [], []
    for cfg in config["apps"]:
        owner_repo = cfg["repo"]
        releases = json.loads(get(f"https://api.github.com/repos/{owner_repo}/releases?per_page=50", api=True))
        releases = [r for r in releases if not r["draft"] and not r["prerelease"]]
        releases.sort(key=lambda r: r["published_at"], reverse=True)
        versions, latest_info, latest_rel = [], None, None
        wanted = (cfg.get("asset") or "").lower()
        for rel in releases:
            if wanted:
                ipa = next((a for a in rel["assets"] if a["name"].lower() == wanted), None)
            else:
                ipa = next((a for a in rel["assets"] if a["name"].lower().endswith(".ipa")), None)
            if not ipa:
                continue
            url = ipa["browser_download_url"]
            info = known.get(url)
            if not info or info.get("ipaSize") != ipa["size"]:
                print(f"  reading {url}", file=sys.stderr)
                info = ipa_info(get(url))
                info["ipaSize"] = ipa["size"]
            entry = {
                "version": info["version"],
                "buildVersion": info["buildVersion"],
                "date": rel["published_at"],
                "localizedDescription": clean_notes(rel["body"]) or rel["name"] or rel["tag_name"],
                "downloadURL": url,
                "size": ipa["size"],
                "minOSVersion": info["minOSVersion"],
                "_perm": info,
            }
            versions.append(entry)
            if latest_info is None:
                latest_info, latest_rel = info, rel
            if len(versions) >= MAX_VERSIONS:
                break
        if not versions:
            print(f"! {owner_repo}: no release with an .ipa, skipped", file=sys.stderr)
            continue

        repo_name = owner_repo.split("/")[1]
        # AltStore / SideStore / LiveContainer / Note's all accept a plain array of
        # screenshot URL strings (LiveContainer does NOT accept the {iphone:[{...}]} form).
        shot_urls = [
            f"https://raw.githubusercontent.com/{owner_repo}/main/docs/screenshots/{name}.png"
            for name in cfg.get("screenshots", [])
        ]

        latest = versions[0]
        app = {
            "name": cfg["name"],
            "bundleIdentifier": latest_info["bundleIdentifier"],
            "developerName": cfg["developerName"],
            "subtitle": cfg["subtitle"],
            "localizedDescription": cfg["localizedDescription"],
            "iconURL": cfg["iconURL"],
            "tintColor": cfg["tintColor"],
            "category": cfg["category"],
            "screenshots": shot_urls,
            "screenshotURLs": shot_urls,
            "versions": versions,
            "appPermissions": {
                "entitlements": latest_info["entitlements"],
                "privacy": latest_info["privacy"],
            },
            # Legacy fields (older AltStore / LiveContainer / Note's source readers)
            "version": latest["version"],
            "versionDate": latest["date"],
            "versionDescription": latest["localizedDescription"],
            "downloadURL": latest["downloadURL"],
            "size": latest["size"],
            "beta": False,
            "website": f"https://github.com/{owner_repo}",
        }
        apps.append(app)
        for v in versions[:3]:
            news.append({
                "identifier": f"{app['bundleIdentifier']}-{v['version']}-{v['buildVersion']}",
                "title": f"{cfg['name']} {v['version']}",
                "caption": f"{cfg['name']} {v['version']} is available. / {cfg['name']} {v['version']} est disponible.",
                "date": v["date"],
                "tintColor": cfg["tintColor"],
                "appID": app["bundleIdentifier"],
                "url": f"https://github.com/{owner_repo}/releases",
                "notify": v is versions[0],
            })
        print(f"{repo_name}: {len(versions)} version(s), latest {latest['version']} ({latest['buildVersion']})", file=sys.stderr)

    # Manual entries are used for explicitly labelled test builds hosted outside
    # GitHub releases. Keep them through every scheduled refresh.
    for manual in config.get("manualApps", []):
        if any(a["bundleIdentifier"] == manual["bundleIdentifier"] for a in apps):
            raise ValueError("Duplicate bundle identifier: " + manual["bundleIdentifier"])
        apps.append(manual)

    src = dict(config["source"])
    src["apps"] = apps
    src["news"] = sorted(news, key=lambda n: n["date"], reverse=True)[:MAX_NEWS]

    # Keep the per-version cache in a separate file so apps.json stays clean.
    cache = {v["downloadURL"]: v["_perm"] for a in apps for v in a["versions"] if "_perm" in v}
    for a in apps:
        for v in a["versions"]:
            v.pop("_perm", None)
    json.dump(cache, open(cache_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, sort_keys=True)

    data = json.dumps(src, ensure_ascii=False, indent=2) + "\n"
    if not os.path.exists(out_path) or open(out_path, encoding="utf-8").read() != data:
        open(out_path, "w", encoding="utf-8").write(data)
        print("apps.json updated", file=sys.stderr)
    else:
        print("apps.json unchanged", file=sys.stderr)


if __name__ == "__main__":
    main()
