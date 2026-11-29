# -*- coding: utf-8 -*-
"""
治水学论纲 第一卷（地基卷）第一~四篇 v2.1：体例统一版 newversion 发布。

v2.1 做的事只有一件：把《治水学自我校准说明 v1.0》§4 的失效边界写进每篇正文，
与本篇原有的证伪／停用条件对齐刻度。论证一个字不改。

- 第一篇：新增「本篇的失效边界」→ F3（语法失效·工具层）
- 第二篇：新增 6.7「本篇的失效边界」→ F3，并说明为什么不是 F2
- 第三篇：第五部分改为「本篇的失效边界与停用条件」→ F1（模式断裂·系统层），
          并区分「停用条件（面向使用者）」与「失效边界（面向框架）」
- 第四篇：新增 5.4「本篇的失效边界」→ F1 + F3（对象在不在 / 工具产不产得出）

发布策略：
- 不新开记录，走 /actions/newversion，概念 DOI 不变，版本 DOI 更新；
- 元数据以 draft 继承值为底，只覆盖 version / publication_date / description（追加 v2.1 段）；
  title / creators / keywords / license / communities 原样保留；
- 文件全部替换为新版 PDF + DOCX（bucket PUT，Content-Type: application/octet-stream）；
- 幂等：若上一记录已是 2.1，直接跳过。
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
VERSION = "2.1"
PUBDATE = "2026-11-29"

V21_NOTE = """

---

**v2.1 修订（2026-11-29）** 本版与《治水学自我校准说明 v1.0》（DOI 10.5281/zenodo.24357739）§4 的失效边界对齐：为每篇补写「本篇的失效边界」，说明本篇的失败落在 F1（模式断裂·系统层）／F2（功能损害累积·后果层）／F3（语法失效·工具层）的哪一层，以及为什么不是另外两层。论证与结论未改，只把「这篇什么时候算失败」写到可检验的刻度上。四篇同批处理。"""

PAPERS = [
    {
        "key": "p1",
        "prev": "24499779",          # 第一篇 v2.0 记录
        "label": "第一篇·从“是什么”到“如何存续”",
        "files": ["DST-Outline-1-Question-Domain-Replacement-v2.1.pdf",
                  "DST-Outline-1-Question-Domain-Replacement-v2.1.docx"],
        "diff": "本篇新增第三章第三节「本篇的失效边界」，落在 F3 语法失效：拿一份具体材料分别用两种问法各判一次，若两次判断完全相同，本篇的入口就是空转。并说明 F1／F2 不适用于本篇——本篇不诊断具体系统，其失败方式是「产不出判断」，不是「判错了」。",
    },
    {
        "key": "p2",
        "prev": "24499784",          # 第二篇 v2.0 记录
        "label": "第二篇·存续优先",
        "files": ["DST-Outline-2-Sustenance-Priority-v2.1.pdf",
                  "DST-Outline-2-Sustenance-Priority-v2.1.docx"],
        "diff": "本篇新增 6.7「本篇的失效边界」，落在 F3：若接受存续优先后推不出任何可检验的结构判断（后续命题只能是「存续很重要」这类同义反复），则它只是换了一个第一前提。并说明为什么不是 F2——F2 属于标本层（诊断在若干真实系统中反复失效），不在本篇射程内。",
    },
    {
        "key": "p3",
        "prev": "24499789",          # 第三篇 v2.0 记录
        "label": "第三篇·模式连续性",
        "files": ["DST-Outline-3-Pattern-Continuity-v2.1.pdf",
                  "DST-Outline-3-Pattern-Continuity-v2.1.docx"],
        "diff": "本篇原「第五部分：可证伪条件与理论边界」改为「第五部分：本篇的失效边界与停用条件」，落在 F1 模式断裂：不变项消失即模式断裂；本篇原有的第二条停用条件正是这一层的具体形态。并新增一段说明「停用条件（面向使用者：哪些对象上不再适用）」与「失效边界（面向框架：整个框架哪一层受损）」刻度不同、不是同义词。",
    },
    {
        "key": "p4",
        "prev": "22789923",          # 第四篇首版记录（此前未做版本化）
        "label": "第四篇·治水实践先在",
        "files": ["DST-Outline-4-Practice-Primacy-v2.1.pdf",
                  "DST-Outline-4-Practice-Primacy-v2.1.docx"],
        "diff": "本篇首次与本系列其余各篇对齐口径，新增 5.4「本篇的失效边界」，落在两层：F1——若「存续相关属性」在具体材料上不可观测（既指认不出哪些是属性，也指认不出其生成痕迹），总设定就没有对象；F3——若接受本设定后分析框架不产生任何可被反驳的判断，它只是一句方法论口号。并说明两层关系：F1 问对象在不在，F3 问工具能不能产得出，前者先于后者。",
    },
]


def call(method, url, **kw):
    for i in range(5):
        try:
            r = requests.request(method, url, headers=kw.pop("headers", H_JSON), timeout=120, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:80]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def run(p):
    print(f"\n=== {p['key']} {p['label']} ===")
    prev = call("GET", f"{API}/{p['prev']}").json()
    cur_ver = str(prev["metadata"].get("version", ""))
    print("   旧记录:", prev.get("doi"), "| version:", cur_ver, "| files:", len(prev.get("files", [])))
    if cur_ver.startswith("2.1"):
        print("   已是 2.1，跳过")
        return {"key": p["key"], "doi": prev.get("doi"), "concept": 0, "skipped": True}

    # 1) 新版本
    draft = call("POST", f"{API}/{p['prev']}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{API}/{did}").json()
    print("   新 draft:", did, "| 继承文件:", len(d.get("files", [])))

    # 2) 删旧文件
    for f in d.get("files", []):
        call("DELETE", f"{API}/{did}/files/{f['id']}")
    print("   已清空继承文件")

    # 3) 上传新文件（bucket PUT，octet-stream）
    bucket = d["links"]["bucket"]
    for name in p["files"]:
        fp = os.path.join(HERE, name)
        data = open(fp, "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    # 4) 元数据：继承 + 覆盖
    md = dict(d["metadata"])
    old_desc = md.get("description", "")
    if "v2.1 修订（" not in old_desc:
        md["description"] = old_desc + V21_NOTE.replace("四篇同批处理。", p["diff"])
    md["version"] = VERSION
    md["publication_date"] = PUBDATE
    # 只传可写字段，剔除 dates 等
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})

    # 5) 发布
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
