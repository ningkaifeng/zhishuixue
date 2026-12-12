# -*- coding: utf-8 -*-
"""
《治水文明与模式连续性——四个关系位置的四千年》v1.0 首次发布（2026-12-12）

策略：先在已有记录里按精确标题搜索，命中则跳过并打印（人工确认），
      未命中才新建 deposition。绝不按宽泛关键词 newversion（论纲第三篇同名含「模式连续性」）。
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
PUBDATE = "2026-12-12"

TITLE = "治水文明与模式连续性——四个关系位置的四千年"
MARK = "治水文明与模式连续性"
FILES = ["ModesContinuity-v1.0.pdf", "ModesContinuity-v1.0.docx"]

DESC = """本书判的是文明的同一性，不是正当性：不问「中华文化是什么」，问「这套组织方式还在不在」。

通行研究——历史学的叙述连续、考古学的物质连续、文明比较的类型学、制度经济学的路径依赖——都在回答「延续了什么」，却很少有人把「凭什么算同一个文明」当作一个需要先立标准的命题。本书换一个问法：不问什么没变，问有没有断，并给出可检验的判据。

全书分三部。第一部 什么是模式连续性：立判据——连续不等于不变、也不等于正当；与历史学、考古学、文明比较、制度经济学四条路径对话，指出它们的共同盲区（把连续当事实、只描述内容不给判据、不处理「断了怎么算」）；给出四个不变项（关系位置）、变化项与断裂期的判读方式，以及「什么算证明这本书错了」的可证伪条件。第二部 解码：四个关系位置的四千年——从跨部落协作、周公制礼、百家争鸣、秦汉大一统，经「成功的代价」与王朝周期律、三千年未有之大变局，到新中国成立与改革开放，直至新的洪水换了形态，逐段检验四个不变项断过没有。第三部 普遍化——连续性不是中华文明的专利，与魏特夫的「治水专制」说分野，结论收束为一句：连续性是可以被检验的。

凡例声明：①判同一性，不判正当性；②起点（跨部落协作，约四千年）是选择，不是客观事实，不使用「五千年」的说法；③判模式，不判文化；④「学科之前」不等于「学科之上」；⑤全书历史判断都加隐含前缀「据文献所见」；⑥框架是普遍的，内容是案例的。许可 CC BY 4.0，全文中文。"""

META = {
    "metadata": {
        "title": TITLE,
        "upload_type": "publication",
        "publication_type": "book",
        "publication_date": PUBDATE,
        "description": DESC,
        "creators": [{"name": "Ning, Kaifeng", "affiliation": "Independent Researcher",
                      "orcid": "0009-0001-4414-6058"}],
        "keywords": ["治水文明", "模式连续性", "四个关系位置", "不变项", "断裂期",
                     "文明同一性", "治水学", "Dynamic Sustenance Theory",
                     "civilizational continuity", "宁凯峰"],
        "language": "zho",
        "license": "cc-by-4.0",
        "version": "1.0",
        "imprint_publisher": "Zenodo",
        "related_identifiers": [
            {"identifier": "10.5281/zenodo.20372186", "relation": "references",
             "resource_type": "publication-preprint"},
            {"identifier": "10.5281/zenodo.21753085", "relation": "references",
             "resource_type": "publication-book"},
            {"identifier": "10.5281/zenodo.23613864", "relation": "references",
             "resource_type": "publication-book"},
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
            print(f"   HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:70]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def main():
    # 1) 查重：精确标题匹配
    print("=== 查重 ===")
    s = requests.get(DEP, headers=H, params={"q": MARK, "size": 30}, timeout=120).json()
    hits = s.get("hits", {}).get("hits", []) if isinstance(s, dict) else []
    for h in hits:
        t = h.get("metadata", {}).get("title", "")
        if TITLE.split("——")[0] in t or t == TITLE:
            print(f"   已存在: {h['id']} | {t} | ver={h.get('metadata',{}).get('version')} | doi={h.get('doi')}")
            print("   已存在同名记录，终止（如确需升版，另建 newversion 通道）")
            return {"skipped": True, "id": h["id"], "doi": h.get("doi")}
    print("   未找到同名记录，继续新建")

    # 2) 新建
    print("=== 新建 deposition ===")
    r = requests.post(DEP, headers=H, data=json.dumps(META), timeout=180)
    if r.status_code not in (200, 201):
        print("   创建失败:", r.status_code, r.text[:300]); raise SystemExit(1)
    dep = r.json(); nid = dep["id"]; bucket = dep["links"]["bucket"]
    print("   deposition:", nid)

    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    out = call("POST", f"{DEP}/{nid}/actions/publish").json()
    print("   ✅ 已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"), "| html:", out.get("links", {}).get("html"))
    res = {"id": nid, "doi": out.get("doi"), "concept": out.get("conceptdoi")}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
