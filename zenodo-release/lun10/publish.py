# -*- coding: utf-8 -*-
"""
论纲第九篇 v2.1（newversion）+ 第十篇 v1.0（首次发布）。

第九篇：本次修订动到定义（新增 2.0 节「型只修饰特征，不修饰系统」等），走 newversion，
        概念 DOI 不变（23113641），上一版 v2.0 记录 24702636。
第十篇：全新篇目，新建记录，首次发布 v1.0。

幂等：第九篇已是 2.1 跳过并对更高版本防倒退；第十篇若已存在同标题记录则跳过。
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

H_AUTH = {"Authorization": "Bearer " + TOKEN}
H_JSON = {**H_AUTH, "Content-Type": "application/json"}
BIN = {**H_AUTH, "Content-Type": "application/octet-stream"}

HERE = os.path.dirname(os.path.abspath(__file__))
PUBDATE = "2026-12-02"
ORCID = "0009-0001-4414-6058"

P9_PREV = "24702636"     # 第九篇 v2.0
P9_VER = "2.1"
P9_FILES = ["DST-Outline-9-Syntax-Lock-v2.1.pdf", "DST-Outline-9-Syntax-Lock-v2.1.docx"]
P9_NOTE = """
**v2.1 修订（2026-12-02）** 本次修订动到定义，不是措辞调整。新增 2.0 节「型只修饰特征，不修饰系统」——给系统定型是对过去应对方式的历史归纳，属刻板印象，与当下状态无关，且越过「只呈现、不判本质」的界线；并据此调整相应的判定规则与证伪结构。（篇内修订说明按作者版次标注为 v2.0；Zenodo 记录版本号取 v2.1，因 v2.0 已由 2026-12-01 那次口径轮占用。）"""

P10_TITLE = "治水学论纲·第十篇：破局逻辑——锁定的结构条件"
P10_VER = "1.0"
P10_FILES = ["DST-Outline-10-Unlocking-Logic-v1.0.pdf", "DST-Outline-10-Unlocking-Logic-v1.0.docx"]
P10_DESC = """本文是《治水学论纲》第十篇，承接第九篇留下的问题：语法锁定的系统里，调整尝试被系统性抵消——那么抵消的机制是什么，它有没有可能被打断。

全文六部分：①封闭循环——锁定为什么调不动（把第九篇只画了一半的循环补全，指出「环内没有解」）；②断点——环从哪里被打开（破局的前提不是意志或资源，而是「解释不了的剩余」；环有四个断点，第三段最有力）；③三种难度——为什么祭祀锁最难（剩余出现的难易决定破局难度，且最难破的破了最深）；④底线——为什么它是边界而不是判据（底线是试错空间的边界，只能由承压者定义）；⑤可证伪条件（五条命题与一条自我限制）；⑥边界与定位。

本文给的是一组结构判断，不是行动方案：不判断该不该破，不承诺破了能成，不替承压者定底线。它回答的是「什么条件下改变才可能发生」，而不是「该怎么做」。核心判断：破局不是解开锁定，是等一个翻译不过去的时刻，并且在那之前，还剩一次机会。"""

P10_KEYWORDS = ["治水学论纲", "破局", "语法锁定", "封闭循环", "结构条件", "解释不了的剩余", "底线", "宁凯峰"]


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


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def publish_nine():
    print("\n=== 第九篇 → v2.1（newversion）===")
    prev = call("GET", f"{DEP}/{P9_PREV}").json()
    cur = str(prev["metadata"].get("version", "")).strip()
    print("   旧记录:", prev.get("doi"), "| version:", cur)
    if cur.startswith(P9_VER):
        print("   已是 2.1，跳过"); return {"key": "p9", "skipped": True}
    if cur and vt(cur) > vt(P9_VER):
        print(f"   !! 当前 {cur} 更高，跳过"); return {"key": "p9", "skipped": True, "reason": "higher"}

    draft = call("POST", f"{DEP}/{P9_PREV}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{DEP}/{did}").json()
    print("   新 draft:", did)
    for f in d.get("files", []):
        call("DELETE", f"{DEP}/{did}/files/{f['id']}")
    bucket = d["links"]["bucket"]
    for name in P9_FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")
    md = dict(d["metadata"])
    if "v2.1 修订（2026-12-02）" not in md.get("description", ""):
        md["description"] = md.get("description", "").split("---")[0] + "\n\n---\n" + P9_NOTE
    md["version"] = P9_VER
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{DEP}/{did}", json={"metadata": md})
    rec = call("POST", f"{DEP}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"key": "p9", "doi": rec.get("doi"), "concept": rec.get("conceptdoi"), "version": P9_VER}


def publish_ten():
    print("\n=== 第十篇 → v1.0（首次发布）===")
    # 幂等：查已发布记录里是否已有同名
    hits = requests.get("https://zenodo.org/api/deposit/depositions",
                        headers=H_JSON, params={"q": '"破局逻辑"', "size": 20}, timeout=120).json()
    lst = hits.get("hits", {}).get("hits", []) if isinstance(hits, dict) else []
    for h in lst:
        t = h.get("metadata", {}).get("title", "")
        if "破局逻辑" in t and "第十篇" in t:
            print("   已存在同篇记录，跳过:", h.get("doi")); return {"key": "p10", "skipped": True, "doi": h.get("doi")}

    meta = {
        "metadata": {
            "title": P10_TITLE,
            "upload_type": "publication",
            "publication_type": "preprint",
            "publication_date": PUBDATE,
            "description": P10_DESC,
            "creators": [{"name": "Ning, Kaifeng", "affiliation": "Independent Researcher",
                          "orcid": ORCID}],
            "keywords": P10_KEYWORDS,
            "language": "zho",
            "license": "cc-by-4.0",
            "version": P10_VER,
            "imprint_publisher": "Zenodo",
            "related_identifiers": [
                {"identifier": "10.5281/zenodo.20372186", "relation": "references",
                 "resource_type": "publication-preprint"},
                {"identifier": "10.5281/zenodo.23113641", "relation": "references",
                 "resource_type": "publication-preprint"},
                {"identifier": "https://zhishuixue.com/", "relation": "isSupplementTo",
                 "resource_type": "publication-other"},
            ],
        }
    }
    r = requests.post(DEP, headers=H_JSON, data=json.dumps(meta), timeout=180)
    if r.status_code not in (200, 201):
        print("   创建失败:", r.status_code, r.text[:300]); raise SystemExit(1)
    dep = r.json()
    did = dep["id"]
    bucket = dep["links"]["bucket"]
    print("   新 deposition:", did)
    for name in P10_FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")
    rec = call("POST", f"{DEP}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"key": "p10", "doi": rec.get("doi"), "concept": rec.get("conceptdoi"), "version": P10_VER}


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out = []
    for key, fn in [("p9", publish_nine), ("p10", publish_ten)]:
        if only and only != key:
            continue
        out.append(fn())
    print("\n=== 汇总 ===")
    for x in out:
        print("  ", x)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
