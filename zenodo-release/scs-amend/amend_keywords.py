# -*- coding: utf-8 -*-
"""SCS v1.0 改关键词（原地更新，不升版）：去掉作者名，加入十张概念卡的中英名"""
import json
import os
import sys
import time

import requests

DEP = "https://zenodo.org/api/deposit/depositions"
REC = "25265530"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}

BASE = ["structural concepts", "concept cards", "decision making",
        "decision shadowing", "structural grammar",
        "Dynamic Sustenance Theory", "SCS"]

CONCEPTS_EN = ["visibility matching", "routine camouflage", "priority displacement",
               "third-party activation", "decay timing", "crisis seizure",
               "misdirected deployment", "habituation feint", "visible tether",
               "outsider vantage"]
CONCEPTS_ZH = ["可见度匹配", "常规伪装", "优先级转移", "借力第三方", "衰减择时",
               "危机取利", "错位部署", "脱敏佯动", "明线牵制", "界外观望"]

KEYWORDS = BASE + CONCEPTS_EN + CONCEPTS_ZH
WRITABLE = ["title", "upload_type", "publication_type", "publication_date", "description",
            "creators", "keywords", "language", "license", "version", "imprint_publisher",
            "related_identifiers", "access_right", "notes"]


def call(method, url, **kw):
    for i in range(5):
        try:
            r = requests.request(method, url, headers=H, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:300]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:80]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def main():
    print("=== 1) 解除编辑锁 ===")
    call("POST", f"{DEP}/{REC}/actions/edit")
    rec = call("GET", f"{DEP}/{REC}").json()
    src = rec.get("metadata", {})
    print("   现有:", src.get("keywords"))
    md = {k: src[k] for k in WRITABLE if src.get(k) is not None}
    md["keywords"] = KEYWORDS
    for k in ("dates", "relations", "prereserve_doi", "doi", "recid", "owners", "status",
              "access_right_category", "resource_type"):
        md.pop(k, None)
    print("=== 2) 写回（%d 条关键词）===" % len(KEYWORDS))
    call("PUT", f"{DEP}/{REC}", json={"metadata": md})
    print("=== 3) 重新发布（原地）===")
    out = call("POST", f"{DEP}/{REC}/actions/publish").json()
    m = out.get("metadata", {})
    print("   ver:", m.get("version"), "| date:", m.get("publication_date"), "| doi:", out.get("doi"))
    print("   keywords(%d):" % len(m.get("keywords", [])), m.get("keywords"))
    res = {"doi": out.get("doi"), "concept": out.get("conceptdoi"), "keywords": m.get("keywords")}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "amend_result.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
