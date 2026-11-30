# -*- coding: utf-8 -*-
"""
治水学论纲 第五~八篇 v2.0：体相口径统一版 newversion 发布。

v2.0 做的事只有一件：统一「体／相」口径——
  体＝动力-规则协同的内在结构（不是动力层），且不可直接观察，只能由相往回推；
  相＝该结构呈现出的特征状态（不是独立层），即关于系统结构的事实判断，五态即其具体形态。
各篇原「动力层是体、特征层是相」的表述按此改写，并在篇首加《体相口径修订（2026-11-30）》说明段。
论证结构不改，只改定义与名词。

发布策略：
- 不新开记录，走 /actions/newversion，概念 DOI 不变，版本 DOI 更新；
- 元数据以 draft 继承值为底，只覆盖 version / publication_date / description（追加 v2.0 段）；
  title / creators / keywords / license / communities 原样保留；
- 文件全部替换为新版 PDF + DOCX（bucket PUT，Content-Type: application/octet-stream）；
- 幂等：若当前版本已是 2.0 直接跳过；若已是更高的 2.x 也跳过并提示（防版本倒退）。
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
PUBDATE = "2026-11-30"

V20_NOTE = """

---

**v2.0 修订（2026-11-30）** 本版统一「体／相」口径：体＝动力-规则协同的内在结构（不是动力层），且不可直接观察、只能由相往回推；相＝该结构呈现出的特征状态（不是独立层），即关于系统结构的事实判断，五态（适应／锁定／固化／讳锁／崩溃）即其具体形态。各篇此前「动力层是体、特征层是相」的表述已按此口径改写，并在篇首加《体相口径修订（2026-11-30）》说明段。论证结构未改，只改定义与名词。与第一~四篇 v2.0／v2.1 同属口径对齐批次。"""

PAPERS = [
    {
        "key": "p5",
        "prev": "22795174",
        "label": "第五篇·三浪不可还原",
        "files": ["DST-Outline-5-Three-Irreducible-Forces-v2.0.pdf",
                  "DST-Outline-5-Three-Irreducible-Forces-v2.0.docx"],
        "diff": "本篇在「三种动能与三元特征」处按新口径改写：体是动力-规则协同的内在结构，相是这一结构呈现出的特征状态，五态即相的具体形态；并在篇首加《体相口径修订（2026-11-30）》，声明此前「动力层是体、特征层是相」的表述废止。论证未改。",
    },
    {
        "key": "p6",
        "prev": "22805434",
        "label": "第六篇·三元互斥穷尽",
        "files": ["DST-Outline-6-Three-Operations-Exhaustive-v2.0.pdf",
                  "DST-Outline-6-Three-Operations-Exhaustive-v2.0.docx"],
        "diff": "本篇补入完整判据句：相是关于系统结构的事实判断，体是该判断所依据的配置；体不可直观察，推不出时须标 judgeable: false，不许硬填。并统一三处「不是动力层」的表述，篇首加《体相口径修订（2026-11-30）》。论证未改。",
    },
    {
        "key": "p7",
        "prev": "22821896",
        "label": "第七篇·体相关系",
        "files": ["DST-Outline-7-Ti-Xiang-Correlation-v2.0.pdf",
                  "DST-Outline-7-Ti-Xiang-Correlation-v2.0.docx"],
        "diff": "本篇是体相关系的正篇，原「动力层是体、特征层是相」的表述按新口径改写为：体是动力-规则协同的内在结构（不是动力层），相是该结构呈现出的特征状态（不是独立层）；篇首加《体相口径修订（2026-11-30）》。论证未改。",
    },
    {
        "key": "p8",
        "prev": "22842961",
        "label": "第八篇·分层异步",
        "files": ["DST-Outline-8-Layered-Asynchrony-v2.0.pdf",
                  "DST-Outline-8-Layered-Asynchrony-v2.0.docx"],
        "diff": "本篇早已校准第七篇的体相读法，本次随系列统一措辞（两处「不是动力层」、一处「不可直接观察」），并保留原有校准记录，篇首加《体相口径修订（2026-11-30）》。论证与结论未改。",
    },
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


def run(p):
    print(f"\n=== {p['key']} {p['label']} ===")
    prev = call("GET", f"{API}/{p['prev']}").json()
    cur_ver = str(prev["metadata"].get("version", ""))
    print("   旧记录:", prev.get("doi"), "| version:", cur_ver, "| files:", len(prev.get("files", [])))
    if cur_ver.startswith(VERSION):
        print(f"   已是 {VERSION}，跳过")
        return {"key": p["key"], "doi": prev.get("doi"), "skipped": True}
    if cur_ver.startswith("2.") and cur_ver != VERSION:
        print(f"   !! 当前已是更高版本 {cur_ver}，跳过以免版本倒退")
        return {"key": p["key"], "doi": prev.get("doi"), "skipped": True, "reason": "higher-version"}

    draft = call("POST", f"{API}/{p['prev']}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{API}/{did}").json()
    print("   新 draft:", did, "| 继承文件:", len(d.get("files", [])))

    for f in d.get("files", []):
        call("DELETE", f"{API}/{did}/files/{f['id']}")
    print("   旧文件已删")

    bucket = d["links"]["bucket"]
    for name in p["files"]:
        fp = os.path.join(HERE, name)
        data = open(fp, "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    old_desc = md.get("description", "")
    if "v2.0 修订（2026-11-30）" not in old_desc:
        md["description"] = old_desc + V20_NOTE + "\n\n**本篇改动**：" + p["diff"]
    md["version"] = VERSION
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})

    rec = call("POST", f"{API}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"key": p["key"], "doi": rec.get("doi"), "concept": rec.get("conceptdoi"),
            "version": VERSION, "files": len(p["files"])}


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out = []
    for p in PAPERS:
        if only and p["key"] != only:
            continue
        out.append(run(p))
    print("\n=== 汇总 ===")
    for x in out:
        print("  ", x)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
