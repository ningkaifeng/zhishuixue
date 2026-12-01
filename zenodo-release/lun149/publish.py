# -*- coding: utf-8 -*-
"""
治水学论纲 第一篇 v2.3 / 第四篇 v2.2 / 第九篇 v2.0：定制修订说明版 newversion 发布。

本轮（2026-12-01）九篇审计完成，55 处改动，8 篇加修订说明。
第五~八篇已于 2026-11-30 发 v2.0（当时已含统一说明）；第二、三篇本轮 0 处改动。
本通道只发真正变了的这三篇：

- 第一篇 v2.3：摘要前加《体相口径修订（2026-12-01）》定制段（含动力层／规则层／相的三分改写）
- 第四篇 v2.2：系列声明后加《本篇修订说明》，四处改动（特征层→规则层；规则抽象为三元特征→三元操作；
                成功／失败→有效／无效；旧站链接→zhishuixue.com）
- 第九篇 v2.0：0.0 前置校准前加《本篇修订说明》，两处改动（2.5 节特征层单一语法固化→相的单一固化；
                母本版本号 v15.1→v15.0＋补丁 v15.2）

策略：newversion（概念 DOI 不变）；文件全换；幂等（已是目标版本跳过，高于目标版本也跳过）。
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
PUBDATE = "2026-12-01"

COMMON = """

---

**%s 修订（2026-12-01）** 本版属 2026-12-01 九篇口径统一轮（全系列 55 处改动、8 篇加修订说明）。"""

PAPERS = [
    {
        "key": "p1",
        "prev": "24689004",          # 第一篇 v2.2
        "ver": "2.3",
        "label": "第一篇·从“是什么”到“如何存续”",
        "files": ["DST-Outline-1-Question-Domain-Replacement-v2.3.pdf",
                  "DST-Outline-1-Question-Domain-Replacement-v2.3.docx"],
        "note": "本篇在摘要前加《体相口径修订（2026-12-01）》：本系列已统一体相口径——体是动力-规则协同的内在结构（不是动力层），相是该结构呈现出的特征状态（不是独立层），五态即相的具体形态。本篇原以「动力层是体、特征层是相」表述，并将三元操作（疏浚／方舟／祭祀）置于「特征层」；现已改写为动力层／规则层／相的三分：三元操作属规则层，三元特征才是相。论证与结论未改。",
    },
    {
        "key": "p4",
        "prev": "24643153",          # 第四篇 v2.1
        "ver": "2.2",
        "label": "第四篇·治水实践先在",
        "files": ["DST-Outline-4-Practice-Primacy-v2.2.pdf",
                  "DST-Outline-4-Practice-Primacy-v2.2.docx"],
        "note": "本篇在系列声明后、摘要前加《本篇修订说明（2026-12-01）》，按系列统一口径修订四处：①「特征层（三元）」改为「规则层（三元）」；②「规则抽象为三元特征」改为「三元操作」；③「成功／失败」改为「有效／无效」（行为保留是有效性判断，非成败评价）；④旧站链接更新为 zhishuixue.com。论证未改。",
    },
    {
        "key": "p9",
        "prev": "23113642",          # 第九篇首版
        "ver": "2.0",
        "label": "第九篇·语法锁定",
        "files": ["DST-Outline-9-Syntax-Lock-v2.0.pdf",
                  "DST-Outline-9-Syntax-Lock-v2.0.docx"],
        "note": "本篇在 0.0 前置校准之前加《本篇修订说明（2026-12-01）》，修订两处：①2.5 节「特征层的单一语法固化」改为「相（特征状态）的单一固化」，「特征层不可在规则层直接修复」改为「相不可在规则层直接修复」；②系列声明与参考文献中的母本版本号由 v15.1 统一为 v15.0（＋补丁 v15.2）。论证未改。",
    },
]


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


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
    print(f"\n=== {p['key']} {p['label']} → v{p['ver']} ===")
    prev = call("GET", f"{API}/{p['prev']}").json()
    cur = str(prev["metadata"].get("version", "")).strip()
    print("   旧记录:", prev.get("doi"), "| version:", cur or "(无)", "| files:", len(prev.get("files", [])))
    if cur and cur.startswith(p["ver"]):
        print("   已是目标版本，跳过")
        return {"key": p["key"], "skipped": True, "doi": prev.get("doi")}
    if cur and vt(cur) > vt(p["ver"]):
        print(f"   !! 当前 {cur} 高于目标 {p['ver']}，跳过")
        return {"key": p["key"], "skipped": True, "doi": prev.get("doi"), "reason": "higher"}

    draft = call("POST", f"{API}/{p['prev']}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{API}/{did}").json()
    print("   新 draft:", did, "| 继承文件:", len(d.get("files", [])))

    for f in d.get("files", []):
        call("DELETE", f"{API}/{did}/files/{f['id']}")

    bucket = d["links"]["bucket"]
    for name in p["files"]:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    tag = f"v{p['ver']} 修订（2026-12-01）"
    if tag not in md.get("description", ""):
        md["description"] = md.get("description", "") + (COMMON % f"v{p['ver']}") + "\n\n**本篇改动**：" + p["note"]
    md["version"] = p["ver"]
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})

    rec = call("POST", f"{API}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"key": p["key"], "doi": rec.get("doi"), "concept": rec.get("conceptdoi"),
            "version": p["ver"], "files": len(p["files"])}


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
