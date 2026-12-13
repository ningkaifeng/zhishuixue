# -*- coding: utf-8 -*-
"""《治水文明与模式连续性》改关键词（原地更新，不产生新版本，DOI 不变）"""
import json
import os
import sys
import time

import requests

DEP = "https://zenodo.org/api/deposit/depositions"
REC = "25111551"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}

KEYWORDS = [
    "模式连续性", "王朝周期律", "李约瑟难题", "治水",
    "动力-规则协同", "承压位置", "中华文明", "制度变迁",
    "pattern continuity", "dynastic cycle", "Needham Question", "hydraulic civilization",
    "force-rule coordination", "burden-bearing position", "Chinese civilization", "institutional change",
]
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
    r = call("POST", f"{DEP}/{REC}/actions/edit")
    print("   state:", r.json().get("state"))

    print("=== 2) 读当前 metadata ===")
    rec = call("GET", f"{DEP}/{REC}").json()
    src = rec.get("metadata", {})
    print("   现有关键词:", src.get("keywords"))
    print("   现有版本:", src.get("version"), "| DOI:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))

    if src.get("keywords") == KEYWORDS:
        print("   关键词已是目标值，跳过")
        return

    md = {k: src[k] for k in WRITABLE if src.get(k) is not None}
    md["keywords"] = KEYWORDS
    for k in ("dates", "relations", "prereserve_doi", "doi", "recid", "owners", "status",
              "access_right_category", "resource_type", "relations"):
        md.pop(k, None)

    print("=== 3) 写回（白名单字段）===")
    print("   将提交字段:", sorted(md.keys()))
    call("PUT", f"{DEP}/{REC}", json={"metadata": md})

    print("=== 4) 重新发布（原地，不升版）===")
    out = call("POST", f"{DEP}/{REC}/actions/publish").json()
    m = out.get("metadata", {})
    print("   version:", m.get("version"), "| publication_date:", m.get("publication_date"))
    print("   DOI:", out.get("doi"), "| concept:", out.get("conceptdoi"))
    print("   keywords:", m.get("keywords"))
    res = {"doi": out.get("doi"), "concept": out.get("conceptdoi"),
           "version": m.get("version"), "keywords": m.get("keywords")}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "amend_result.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
