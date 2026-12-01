# -*- coding: utf-8 -*-
"""
《治水文明与载体独立性》《治水文明与自主知识体系建设》v2.0 发布（newversion）。

两本均为 2026-12 修订版，正文与结构经作者修订。
策略：newversion（概念 DOI 不变，版本 DOI 更新）；文件全换（PDF + DOCX）；
幂等：已是 2.0 跳过；若当前高于 2.0 也跳过（防倒退）。
"""
import json
import os
import sys
import time
from urllib.parse import quote

import requests

API = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")

H_AUTH = {"Authorization": "Bearer " + TOKEN}
H_JSON = {**H_AUTH, "Content-Type": "application/json"}
BIN = {**H_AUTH, "Content-Type": "application/octet-stream"}

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "2.0"
PUBDATE = "2026-12-01"

BOOKS = [
    {
        "key": "carrier",
        "prev": "23613865",
        "label": "治水文明与载体独立性",
        "files": ["DST-Civilization-Carrier-Independence-v2.0.pdf",
                  "DST-Civilization-Carrier-Independence-v2.0.docx"],
        "note": "本书提出「载体」维度与载体独立性三级判据（载体依附／载体跨越／载体独立），以跨文明对照说明文明长周期存续依托于语法能否脱离特定载体运行。v2.0 为 2026-12 修订版，正文与结构经作者修订；具体改动以本版正文为准，上一版仍可经版本 DOI 查阅。",
    },
    {
        "key": "aks",
        "prev": "21753086",
        "label": "治水文明与自主知识体系建设",
        "files": ["DST-Civilization-Autonomous-Knowledge-v2.0.pdf",
                  "DST-Civilization-Autonomous-Knowledge-v2.0.docx"],
        "note": "本书回答「自主知识体系如何建设」，以治水学为个案给出从存续原点出发的元理论路径与配套工具包。v2.0 为 2026-12 修订版，正文与结构经作者修订；具体改动以本版正文为准，上一版仍可经版本 DOI 查阅。",
    },
]


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def call(method, url, **kw):
    headers = kw.pop("headers", H_JSON)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"   重试 {i + 1}: {str(e)[:80]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def run(b):
    print(f"\n=== {b['key']} {b['label']} → v{VERSION} ===")
    prev = call("GET", f"{API}/{b['prev']}").json()
    cur = str(prev["metadata"].get("version", "")).strip()
    print("   旧记录:", prev.get("doi"), "| version:", cur or "(无)", "| files:", len(prev.get("files", [])))
    if cur and cur.startswith(VERSION):
        print("   已是 2.0，跳过")
        return {"key": b["key"], "skipped": True, "doi": prev.get("doi")}
    if cur and vt(cur) > vt(VERSION):
        print(f"   !! 当前 {cur} 高于目标，跳过")
        return {"key": b["key"], "skipped": True, "reason": "higher"}

    draft = call("POST", f"{API}/{b['prev']}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{API}/{did}").json()
    print("   新 draft:", did, "| 继承文件:", len(d.get("files", [])))

    for f in d.get("files", []):
        call("DELETE", f"{API}/{did}/files/{f['id']}")

    bucket = d["links"]["bucket"]
    for name in b["files"]:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    tag = "v2.0 修订（2026-12-01）"
    if tag not in md.get("description", ""):
        md["description"] = md.get("description", "") + "\n\n---\n\n**" + tag + "** " + b["note"]
    md["version"] = VERSION
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})

    rec = call("POST", f"{API}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"key": b["key"], "doi": rec.get("doi"), "concept": rec.get("conceptdoi"),
            "version": VERSION, "files": len(b["files"])}


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out = []
    for b in BOOKS:
        if only and b["key"] != only:
            continue
        out.append(run(b))
    print("\n=== 汇总 ===")
    for x in out:
        print("  ", x)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
