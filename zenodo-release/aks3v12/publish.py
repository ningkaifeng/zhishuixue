# -*- coding: utf-8 -*-
"""
《治水文明与模式连续性》v1.1 → v1.2（2026-12-14）

对外版本号 v1.2（理论库内部为 v1.4，内部号不对外）。
概念 DOI 10.5281/zenodo.25111550 不变。
本版改动：术语统一——「王朝周期律」全书改为「王朝循环」；关键词同步。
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
PUBDATE = "2026-12-14"

VER = "1.2"
PREV = "25151540"
MARK = "治水文明与模式连续性"
FILES = ["ModesContinuity-v1.2.pdf", "ModesContinuity-v1.2.docx"]
NOTE = ("v1.2（2026-12-14）修订：术语统一——把「王朝周期律」全书改为「王朝循环」（第十二章章名与正文共十处），"
        "以避免与「历史周期率」这一政治史提法混同；四个不变项、判据、结构与结论均不变，"
        "关键词中的「王朝周期律」同步改为「王朝循环」。")
KEYWORDS = [
    "模式连续性", "王朝循环", "李约瑟难题", "治水",
    "动力-规则协同", "承压位置", "中华文明", "制度变迁",
    "pattern continuity", "dynastic cycle", "Needham Question", "hydraulic civilization",
    "force-rule coordination", "burden-bearing position", "Chinese civilization", "institutional change",
]


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def call(method, url, **kw):
    headers = kw.pop("headers", H)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:70]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def locate():
    b = int(PREV)
    for c in (str(b), str(b + 1), str(b - 1)):
        r = call("GET", f"{DEP}/{c}")
        if r.status_code != 200:
            continue
        j = r.json()
        t = j.get("metadata", {}).get("title", "")
        if MARK in t:
            print(f"   命中 {c}: {t[:40]} | state={j.get('state')} | ver={j.get('metadata',{}).get('version')}")
            return c, j
    print("   按标题搜索")
    s = requests.get(DEP, headers=H, params={"q": MARK, "size": 20}, timeout=120).json()
    for h in (s.get("hits", {}).get("hits", []) if isinstance(s, dict) else []):
        t = h.get("metadata", {}).get("title", "")
        if MARK in t:
            print(f"   搜索命中 {h['id']}: {t[:40]} | ver={h.get('metadata',{}).get('version')}")
            return str(h["id"]), h
    return None, None


def main():
    print(f"=== 模式连续性 → v{VER} ===")
    did, rec = locate()
    if not did:
        print("   未找到原始记录，终止")
        raise SystemExit(2)

    cur = str(rec.get("metadata", {}).get("version", "")).strip()
    if cur.startswith(VER):
        print("   已是目标版本，跳过"); return {"skipped": True}
    if cur and vt(cur) > vt(VER):
        print(f"   当前 {cur} 更高，跳过"); return {"skipped": True, "reason": "higher"}

    draft = call("POST", f"{DEP}/{did}/actions/newversion").json()
    nid = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{DEP}/{nid}").json()
    print("   新 draft:", nid)
    for f in d.get("files", []):
        call("DELETE", f"{DEP}/{nid}/files/{f['id']}")
    bucket = d["links"]["bucket"]
    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    md["description"] = md.get("description", "") + f"\n\n---\n\n**v{VER} 修订（{PUBDATE}）** {NOTE}"
    md["version"] = VER
    md["publication_date"] = PUBDATE
    md["keywords"] = KEYWORDS
    for k in ("dates", "relations", "prereserve_doi"):
        md.pop(k, None)
    call("PUT", f"{DEP}/{nid}", json={"metadata": md})
    out = call("POST", f"{DEP}/{nid}/actions/publish").json()
    print("   ✅ 已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"))
    res = {"id": nid, "doi": out.get("doi"), "concept": out.get("conceptdoi"), "version": VER}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
