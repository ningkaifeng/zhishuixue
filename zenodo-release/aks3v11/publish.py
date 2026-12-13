# -*- coding: utf-8 -*-
"""
《治水文明与模式连续性》v1.0 → v1.1（2026-12-13）

对外版本号 v1.1（内部迭代版不对公开）。
概念 DOI 10.5281/zenodo.25111550 不变，版本走 newversion。
幂等：目标版本已达则跳过；高于目标也跳过（防倒退）。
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
PUBDATE = "2026-12-13"

VER = "1.1"
PREV = "25111551"
MARK = "治水文明与模式连续性"
FILES = ["ModesContinuity-v1.1.pdf", "ModesContinuity-v1.1.docx"]
NOTE = ("v1.1（2026-12-13）修订：①章号改为全书连续编号（第一至第二十章，原为部内自编）；"
        "②正文增补约八千字与两个表，第二部「解码：四个关系位置的四千年」各章的材料与论证补强；"
        "③凡例、四个不变项与结论口径不变——判同一性不判正当性、起点是选择不是事实、判模式不判文化、「学科之前」不等于「学科之上」，结论仍是「连续性是可以被检验的」。")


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
