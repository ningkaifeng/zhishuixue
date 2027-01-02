# -*- coding: utf-8 -*-
"""《治水文明与自主知识体系建设》v3.0（对外 3.0 = 理论库 v3.1）发布（newversion）。
上一版 v2.0 = record 24707522（concept DOI 21753085 不变）。
v3.0 是一次重写：结构全换（五部、十九章 + 序 + 三份附录），问法换成「一套知识体系靠什么维持自身」。
幂等：已是 3.x 跳过。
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
PREV = "24707522"          # v2.0 record
VERSION = "3.0"
PUBDATE = "2027-01-02"
FILES = ["DST-Civilization-Autonomous-Knowledge-v3.0.pdf",
         "DST-Civilization-Autonomous-Knowledge-v3.0.docx"]

DESC = """<p>这本书问一个问题：<strong>一套知识体系，靠什么在一个流变的时代里维持自身？</strong></p>

<p>它先说在「是什么」的问题域里写不下去：只要问「自主知识体系是什么」，就得给出一套本体论；而当本体论被用来答第一句「它是什么」时，它要给一条不变的本性——排他、静态，还要能容纳中华文明与人类命运共同体：三重要求互相打架。换问之后，只用三件东西：边界、维持、失效；再落成「四问，不评分」的读法。</p>

<p>全书<strong>五部十九章</strong>（外加序与三份附录）：第一部（第一至四章）说「是什么」这条路为什么走不通，并换成「如何维持」；第二部（第五至八章）立边界、维持、失效三件，与「四问，不评分」的读法；第三部（第九至十二章）拿这三件去读「自主知识体系」——三重自主是三条读数，不是定义；六维能力与健康度是换域之后的一次试用；语法锁定是知识体系的一种失效；第十二章给出「什么算证明这本书错了」。第四部（第十三至十六章）以四例检验：中国经学与科举、佛教东传、西学东渐、苏联／日本明治／当代 AI。第五部（第十七至十九章）守两条边：不是更根本，只是另一个入口；不替代，只补位。</p>

<p><strong>v3.0 是一次重写，不是小幅修订</strong>（2027-01-02）：结构全换——五部、十九章，加序与三份附录；v2.0 的九章结构不再沿用。论点换了问法：不问「自主知识体系是什么」，改问「一套知识体系，靠什么在一个流变的时代里维持自身」。上一版（v2.0）留档，仍可经版本 DOI 查阅。</p>

<p>本书不主张自己是一套本体论，也不提供政策方案与量化指标。它提供的是一套可以被反例推翻的分析工具。</p>"""

KEYWORDS = ["自主知识体系", "问题域", "存续", "结构判断", "边界", "语法锁定",
            "治水学", "Dynamic Sustenance Theory", "autonomous knowledge system",
            "philosophy of knowledge", "interdisciplinary social sciences"]


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def call(method, url, **kw):
    headers = kw.pop("headers", H_JSON)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP " + str(r.status_code) + " " + r.text[:200], flush=True)
        except Exception as e:
            print("   重试 " + str(i + 1) + ": " + str(e)[:80], flush=True)
        time.sleep(4)
    raise SystemExit("请求失败 " + url)


def main():
    prev = call("GET", API + "/" + PREV).json()
    cur = str(prev["metadata"].get("version", "")).strip()
    print("旧记录:", prev.get("doi"), "| version:", cur or "(无)", "| files:", len(prev.get("files", [])),
          flush=True)
    if cur and vt(cur) >= vt(VERSION):
        print("已是 " + cur + "（>= " + VERSION + "），跳过", flush=True)
        return {"skipped": True, "doi": prev.get("doi"), "version": cur}

    draft = call("POST", API + "/" + PREV + "/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", API + "/" + did).json()
    print("新 draft:", did, "| 继承文件:", len(d.get("files", [])), flush=True)

    for f in d.get("files", []):
        call("DELETE", API + "/" + did + "/files/" + f["id"])

    bucket = d["links"]["bucket"]
    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", bucket + "/" + quote(name), headers=BIN, data=data)
        print("↑", name, len(data), "B", flush=True)

    md = dict(d["metadata"])
    md["description"] = DESC
    md["version"] = VERSION
    md["publication_date"] = PUBDATE
    md["keywords"] = KEYWORDS
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", API + "/" + did, json={"metadata": md})

    rec = call("POST", API + "/" + did + "/actions/publish").json()
    print("✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"), "| version:",
          rec.get("metadata", {}).get("version"), flush=True)
    out = {"doi": rec.get("doi"), "concept": rec.get("conceptdoi"), "id": rec.get("id"),
           "version": rec.get("metadata", {}).get("version"),
           "files": [f.get("filename") for f in rec.get("files", [])]}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
