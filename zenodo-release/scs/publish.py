# -*- coding: utf-8 -*-
"""
结构概念集（Structural Concept Set, SCS）第一批 — 首次发布（2026-12-16）

新建 concept（v1.0，Batch 1: SCS-0001–SCS-0010）。
幂等：已存在同标题记录则跳过并打印。
"""
import json
import os
import sys
import time
from urllib.parse import quote

import requests

DEP = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}
BIN = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/octet-stream"}
HERE = os.path.dirname(os.path.abspath(__file__))
PUBDATE = "2026-12-16"

TITLE = "Structural Concept Set (SCS) — Concept Cards, Batch 1 (SCS-0001–SCS-0010)"
MARK = "Structural Concept Set (SCS)"
FILES = [
    "Structural-Concept-Set-Batch-1-v1.0.pdf",
    "Structural-Concept-Set-Batch-1-v1.0.docx",
    "scs-cards.jsonl",
    "scs-longphrases.jsonl",
    "scs-index.json",
    "README.md",
]
DESC = """Structural Concept Set (SCS) — Concept Cards, Batch 1 (SCS-0001 to SCS-0010), v1.0 (2026-12-16).

The Structural Concept Set turns compressed practical judgments into named concept cards: each card decompresses one recurring structure into a nameable, quotable, misuse-checked and falsifiable unit.

A card has six core fields — name & one-sentence definition; the cut (what it separates from what); three diagnostic questions; misuse (2–3 common misreadings); boundary / when it fails; a worked example — plus three attached lines: provenance (the decision case it rests on + the long-phrase entry), transfer test (structural transfer only, not case success), and adjacent (adjacent literatures and the single axis this card cuts).

Batch 1 contains 10 cards, bilingual (English main text with Chinese parallel). By design the card body carries no idiom, allusion or dynasty; long phrases are registered only in the long-phrase table (scs-longphrases.jsonl).

Citation rule: cite a card together with the decision case it rests on (e.g. SCS-0001 ← B-0041).

Files: merged PDF and DOCX of the ten cards; scs-cards.jsonl (one card per row, full bilingual structured fields); scs-longphrases.jsonl (long-phrase ↔ concept registry); scs-index.json (machine-readable index); README.md. License CC BY 4.0.

中文：结构概念集（SCS）第一批——SCS-0001 至 SCS-0010 共十张双语概念卡，v1.0，2026-12-16。每张卡六字段＋三项附注；卡正文不出现成语，长语只在对照表登记；引用须连同判例编号（如 SCS-0001 ← B-0041）。"""

META = {
    "metadata": {
        "title": TITLE,
        "upload_type": "dataset",
        "publication_date": PUBDATE,
        "description": DESC,
        "creators": [{"name": "Ning, Kaifeng", "affiliation": "Independent Researcher",
                      "orcid": "0009-0001-4414-6058"}],
        "keywords": ["structural concepts", "concept cards", "decision making",
                     "decision shadowing", "structural grammar",
                     "Dynamic Sustenance Theory", "SCS", "宁凯峰"],
        "language": "eng",
        "license": "cc-by-4.0",
        "version": "1.0",
        "imprint_publisher": "Zenodo",
        "related_identifiers": [
            {"identifier": "10.5281/zenodo.23664767", "relation": "references",
             "resource_type": "dataset"},
            {"identifier": "10.5281/zenodo.20372186", "relation": "references",
             "resource_type": "publication-preprint"},
            {"identifier": "https://zhishuixue.com/", "relation": "isSupplementTo",
             "resource_type": "publication-other"},
        ],
    }
}


def call(method, url, **kw):
    headers = kw.pop("headers", H)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:250]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:70]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def main():
    print("=== 查重 ===")
    s = requests.get(DEP, headers=H, params={"q": MARK, "size": 30}, timeout=120).json()
    hits = s.get("hits", {}).get("hits", []) if isinstance(s, dict) else []
    for h in hits:
        t = h.get("metadata", {}).get("title", "")
        if "Structural Concept Set" in t or "结构概念集" in t:
            print(f"   已存在: {h['id']} | {t} | ver={h.get('metadata',{}).get('version')} | doi={h.get('doi')}")
            print("   已存在同名记录，跳过（升版另走 newversion 通道）")
            return {"skipped": True, "id": h["id"], "doi": h.get("doi")}
    print("   未找到，继续新建")

    r = requests.post(DEP, headers=H, data=json.dumps(META), timeout=180)
    if r.status_code not in (200, 201):
        print("   创建失败:", r.status_code, r.text[:400]); raise SystemExit(1)
    dep = r.json(); nid = dep["id"]; bucket = dep["links"]["bucket"]
    print("   deposition:", nid, "| 预分配 DOI:", dep.get("metadata", {}).get("prereserve_doi"))

    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    out = call("POST", f"{DEP}/{nid}/actions/publish").json()
    print("   ✅ 已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"))
    res = {"id": nid, "doi": out.get("doi"), "concept": out.get("conceptdoi")}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
