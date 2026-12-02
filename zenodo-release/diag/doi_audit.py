# -*- coding: utf-8 -*-
"""一次性体检：核对 papers.yml 里每个作品的 doi 是否指向「概念 DOI」，并列出实际版本。"""
import json
import os
import time

import requests
import yaml

API = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}

d = yaml.safe_load(open("papers.yml", encoding="utf-8"))
works = d["works"]
print(f"作品数 {len(works)}\n")

rows = []
for w in works:
    doi = str(w.get("doi", ""))
    ver_doi = str(w.get("doi_version", ""))
    label = w.get("card_title") or w.get("title")
    if "zenodo" not in doi.lower():
        rows.append((w["id"], doi, "非 Zenodo（跳过）", "", ""))
        continue
    rid = doi.rstrip("/").split(".")[-1]
    try:
        r = requests.get(f"{API}/{rid}", headers=H, timeout=60)
        if r.status_code != 200:
            rows.append((w["id"], doi, f"HTTP {r.status_code}", "", ""))
            continue
        j = r.json()
        concept = str(j.get("conceptdoi") or "").split(".")[-1]
        cur_ver = str(j.get("metadata", {}).get("version", ""))
        is_concept = (concept == rid)
        rows.append((w["id"], doi, "概念 ✅" if is_concept else f"版本 ❌（概念是 {concept}）",
                     cur_ver, str(w.get("version_label", ""))))
    except Exception as e:
        rows.append((w["id"], doi, f"ERR {str(e)[:30]}", "", ""))
    time.sleep(0.3)

print(f"{'id':16s} {'doi':30s} {'判定':28s} {'Zenodo版本':12s} {'yml标注':10s}")
bad = []
for a, b, c, dv, lv in rows:
    print(f"{a:16s} {b:30s} {c:28s} {dv:12s} {lv:10s}")
    if "❌" in c:
        bad.append((a, b, c))

print("\n=== 需要修正的（doi 填了版本 DOI）===")
for a, b, c in bad:
    print("  ", a, b, c)
print("合计", len(bad), "条")
