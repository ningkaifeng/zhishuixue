# -*- coding: utf-8 -*-
"""
《治水文明》两本：原地更新 Zenodo 描述（不产生新版本，版本号与 DOI 不变）。

流程（legacy depositions API）：
  GET /depositions/{id} → 判幂等 →
  POST /{id}/actions/edit → GET 取完整 metadata →
  PUT /{id}（只改 description，剔除 dates/relations/prereserve_doi）→
  POST /{id}/actions/publish
"""
import json
import os
import sys
import time

import requests

API = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")

H_AUTH = {"Authorization": "Bearer " + TOKEN}
H_JSON = {**H_AUTH, "Content-Type": "application/json"}

D_AKS = """本书要回答一个问题：自主知识体系建设得好不好，该用什么标准来评判？

现有讨论多在「应然标准」上用力——列出理想的知识体系应该具备哪些特征，再倒推现状差距。本书换一条路：以「存续」为分析起点，问这套知识体系靠什么维持自身，用动力-规则协同的框架去看它能不能在变化中接续。

全书分三条线：前四章确立分析起点与核心语法（存续、洪水、治水实践、三浪三元）；第五至八章把语法用于三个对象（文明、国家、知识体系），并落到方法论；第九章收束全书，回答「凭什么用这个视角」，并给出四条失效条件。

本书不主张自己是一套本体论，也不提供政策方案与量化指标。它提供的是一套可以被反例推翻的分析工具：若某个文明在长期严重失配下反而实现了长周期存续，本书的核心判断即被推翻。"""

D_CARRIER = """本书要回答一个问题：文明为什么会中断？

地理、制度、文化、外部冲击，每一种解释都有坚实证据，也各自都留下解释不了的反例。本书认为，缺的是一个能把它们串起来的维度——载体。

核心判据叫「载体独立性」：一套治水智慧在多大程度上能脱离它的初始载体（特定地域、族群、政权、语言、技术条件）继续存活。判据分三级——依附、跨越、独立。三级不是等级，是位置：智慧脱离原载体之后，存在于哪里。

全书四部：第一部给尺子（定义、三级判据、操作化、与适配度的双轴关系）；第二部沿着时间量（大禹、郡县制、科举、漕运河督）；第三部对着结构量（中医、节气、都江堰、大一统），并设罗马水道为反例；第四部把尺子交出去。

本书做的是回溯性解释，不是预测检验——历史案例的结局都是已知的。它也不评判文明优劣：一个文明载体独立性低，不代表它「差」，只代表它的智慧没备份。"""

TARGETS = [
    {"id": "24707522", "label": "治水文明与自主知识体系建设（v2.0）",
     "desc": D_AKS, "mark": "该用什么标准来评判"},
    {"id": "24707518", "label": "治水文明与载体独立性（v2.0）",
     "desc": D_CARRIER, "mark": "文明为什么会中断"},
]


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


def run(t):
    print(f"\n=== {t['label']} ({t['id']}) ===")
    cur = call("GET", f"{API}/{t['id']}").json()
    old = cur.get("metadata", {}).get("description", "")
    print("   当前状态:", cur.get("state"), "| 描述长度:", len(old))
    if t["mark"] in old:
        print("   描述已是新版，跳过")
        return {"id": t["id"], "skipped": True}

    call("POST", f"{API}/{t['id']}/actions/edit")
    d = call("GET", f"{API}/{t['id']}").json()
    md = dict(d["metadata"])
    md["description"] = t["desc"].replace("\n", "<br>")
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{t['id']}", json={"metadata": md})
    rec = call("POST", f"{API}/{t['id']}/actions/publish").json()
    print("   ✅ 已更新（不产生新版本）:", rec.get("doi"), "| version:", rec.get("metadata", {}).get("version"))
    return {"id": t["id"], "doi": rec.get("doi"), "version": rec.get("metadata", {}).get("version")}


if __name__ == "__main__":
    out = [run(t) for t in TARGETS]
    print("\n=== 汇总 ===")
    for x in out:
        print("  ", x)
