# -*- coding: utf-8 -*-
"""
《共享问题域与止步处——对过程、关系、动词诸本体论及 persistence 的文献定位》首次发布（2026-12-30）

对外版本 v1.0（原稿内部版号 v0.7，对外不露）。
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
PUBDATE = "2026-12-30"

TITLE = "共享问题域与止步处——对过程、关系、动词诸本体论及 persistence 的文献定位"
MARK = "共享问题域与止步处"
FILES = ["Shared-Problem-Domain-and-Where-It-Stops-v1.0.md"]
DESC = """本文把与「存续」相邻的四族文献——过程／关系／动词诸本体论、元本体论（meta-ontology）、persistence 讨论、以及「另开一栏」的尝试——放在同一张表上，逐族标出已到之处与止步之处，并给出三条可操作的判据：① 并置诸本体论并指认共享问题域；② 把 persistence 从该问题域的收编中析出；③ 给出不依赖本体论承诺、且附失效条件与止步处的差异判据。检索读数：① 已到；② 只见收编实录，未见析出；③ 未见。全篇为文献定位（文献依据层，非理论层），不评高下、不代签被引作者意图、不把「未见」读成「没有」；并写明该判据自身的失效条件与一条回防（判据不得变成新的本体论）。

English: This note is a literature-positioning paper (a basis layer, not a theoretical claim). It places four adjacent families of literature on one table — process / relational / verbal ontologies, meta-ontology, the persistence debates, and attempts to "open another column" — marks where each has arrived and where it stops, and states three checkable criteria: (1) juxtapose the ontologies and name the shared problem domain; (2) extract persistence from that domain's assimilation; (3) offer a difference criterion that does not rely on ontological commitment and carries its own failure conditions. Retrieval reading: (1) reached; (2) only records of assimilation, no extraction; (3) not found. It does not rank authors, does not sign intentions on their behalf, and does not read "not found" as "does not exist." Written in Chinese.

官方网站 / Official site: https://zhishuixue.com/"""

META = {
    "metadata": {
        "title": TITLE,
        "upload_type": "publication",
        "publication_type": "preprint",
        "publication_date": PUBDATE,
        "description": DESC,
        "creators": [{"name": "Ning, Kaifeng", "affiliation": "Independent Researcher",
                      "orcid": "0009-0001-4414-6058"}],
        "keywords": ["共享问题域", "止步处", "文献定位", "过程本体论", "关系本体论",
                     "动词存在论", "persistence", "元本体论", "存在域", "存续域",
                     "结构显影", "治水学", "Dynamic Sustenance Theory"],
        "language": "zho",
        "license": "cc-by-4.0",
        "version": "1.0",
        "imprint_publisher": "Zenodo",
        "related_identifiers": [
            {"identifier": "10.5281/zenodo.24436102", "relation": "references",
             "resource_type": "publication-preprint"},
            {"identifier": "10.5281/zenodo.23056450", "relation": "references",
             "resource_type": "publication-preprint"},
            {"identifier": "10.5281/zenodo.22088570", "relation": "references",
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
            print("   HTTP %d %s" % (r.status_code, r.text[:250]), flush=True)
        except Exception as e:
            print("   retry %d: %s" % (i + 1, str(e)[:70]), flush=True)
        time.sleep(4)
    raise SystemExit("请求失败")


def main():
    print("=== 查重 ===", flush=True)
    s = requests.get(DEP, headers=H, params={"q": MARK, "size": 30}, timeout=120).json()
    hits = s.get("hits", {}).get("hits", []) if isinstance(s, dict) else []
    for h in hits:
        if MARK in (h.get("metadata", {}).get("title", "") or ""):
            print("   已存在:", h.get("id"), h.get("metadata", {}).get("title", "")[:60], "|", h.get("doi"))
            res = {"skipped": True, "id": h.get("id"), "doi": h.get("doi")}
            with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
                json.dump(res, f, ensure_ascii=False, indent=1)
            return res

    print("=== 新建 ===", flush=True)
    r = requests.post(DEP, headers=H, json=META, timeout=180)
    if r.status_code not in (200, 201):
        print("   创建失败:", r.status_code, r.text[:400], flush=True)
        raise SystemExit(1)
    dep = r.json()
    nid = dep["id"]
    bucket = dep["links"]["bucket"]
    print("   deposition:", nid, "| 预分配 DOI:", dep.get("metadata", {}).get("prereserve_doi"), flush=True)
    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", bucket + "/" + quote(name), headers=BIN, data=data)
        print("   ↑ " + name + " " + str(len(data)) + " B", flush=True)

    out = call("POST", DEP + "/" + str(nid) + "/actions/publish").json()
    print("   已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"), flush=True)
    res = {"id": nid, "doi": out.get("doi"), "concept": out.get("conceptdoi")}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
