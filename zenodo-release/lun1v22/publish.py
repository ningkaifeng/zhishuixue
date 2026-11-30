# -*- coding: utf-8 -*-
"""
治水学论纲 第一篇 v2.2：体相口径补句版 newversion 发布。

v2.2 只做一件事：在论述「三元（疏浚／方舟／祭祀）」处补一句——
「三类操作在系统上留下的特征，即相；五态（适应／锁定／固化／讳锁／崩溃）是其具体形态」，
与第五~八篇 v2.0 的体相口径统一。论证与结构未改，不升篇内版本号。

发布策略：newversion（概念 DOI 22088570 不变，版本 DOI 更新）；文件全换；幂等（已是 2.2 跳过）。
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
VERSION = "2.2"
PUBDATE = "2026-11-30"
PREV = "24643143"          # 第一篇 v2.1 记录
CONCEPT = "22088570"

FILES = ["DST-Outline-1-Question-Domain-Replacement-v2.2.pdf",
         "DST-Outline-1-Question-Domain-Replacement-v2.2.docx"]

NOTE = """

---

**v2.2 修订（2026-11-30）** 本版只补一处体相口径：在论述三元（疏浚／方舟／祭祀）处写明「三类操作在系统上留下的特征，即相；五态（适应／锁定／固化／讳锁／崩溃）是其具体形态」，与第五~八篇 v2.0 的统一口径对齐。论证与结构未改，篇内不另标版本号。"""


def call(method, url, **kw):
    headers = kw.pop("headers", H_JSON)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=120, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"   重试 {i + 1}: {str(e)[:80]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def main():
    prev = call("GET", f"{API}/{PREV}").json()
    cur = str(prev["metadata"].get("version", ""))
    print("旧记录:", prev.get("doi"), "| version:", cur, "| files:", len(prev.get("files", [])))
    def vt(v):
        return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)

    if cur.startswith(VERSION):
        print(f"已是 {VERSION}，跳过")
        return
    if vt(cur) > vt(VERSION):
        print(f"!! 当前 {cur} 高于目标 {VERSION}，跳过以免版本倒退")
        return

    draft = call("POST", f"{API}/{PREV}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{API}/{did}").json()
    print("新 draft:", did, "| 继承文件:", len(d.get("files", [])))

    for f in d.get("files", []):
        call("DELETE", f"{API}/{did}/files/{f['id']}")
    print("旧文件已删")

    bucket = d["links"]["bucket"]
    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    if "v2.2 修订（2026-11-30）" not in md.get("description", ""):
        md["description"] = md.get("description", "") + NOTE
    md["version"] = VERSION
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})

    rec = call("POST", f"{API}/{did}/actions/publish").json()
    print("✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    out = {"key": "p1", "doi": rec.get("doi"), "concept": rec.get("conceptdoi"), "version": VERSION}
    print("=== 汇总 ===", out)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump([out], f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
