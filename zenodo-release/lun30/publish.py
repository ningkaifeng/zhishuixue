# -*- coding: utf-8 -*-
"""
论纲十篇统一升 v3.0（全系列体例统一版）。

十篇全部走 newversion：概念 DOI 不变，版本 DOI 更新。
每篇上传 PDF + DOCX（今日修订稿），version=3.0，publication_date=2026-12-04，
description 末尾追加统一说明。

幂等：已是 3.0 或更高则跳过。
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
PUBDATE = "2026-12-04"
VER = "3.0"

V3NOTE = ("**v3.0（2026-12-04）** 论纲十篇统一版本号至 3.0。本次为全系列体例统一修订"
          "（体相口径归一、术语精度、篇间一致性），各篇具体改动见文内「本篇修订说明」。")

WORKS = [
    {"n": 1,  "prev": "24702630", "slug": "Question-Domain-Replacement"},
    {"n": 2,  "prev": "24643149", "slug": "Sustenance-Priority"},
    {"n": 3,  "prev": "24643150", "slug": "Pattern-Continuity"},
    {"n": 4,  "prev": "24702631", "slug": "Practice-Primacy"},
    {"n": 5,  "prev": "24688711", "slug": "Three-Irreducible-Forces"},
    {"n": 6,  "prev": "24688718", "slug": "Three-Operations-Exhaustive"},
    {"n": 7,  "prev": "24688723", "slug": "Ti-Xiang-Correlation"},
    {"n": 8,  "prev": "24688727", "slug": "Layered-Asynchrony"},
    {"n": 9,  "prev": "24735103", "slug": "Syntax-Lock"},
    {"n": 10, "prev": "24737069", "slug": "Unlocking-Logic"},
]


def call(method, url, **kw):
    headers = kw.pop("headers", H_JSON)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=240, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
            if r.status_code == 404:
                raise SystemExit("404 资源不存在：" + url)
        except SystemExit:
            raise
        except Exception as e:
            print(f"   重试 {i + 1}: {str(e)[:100]}")
        time.sleep(5)
    raise RuntimeError("请求失败: " + url)


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def one(w):
    n = w["n"]
    files = [f"DST-Outline-{n}-{w['slug']}-v{VER}.pdf",
             f"DST-Outline-{n}-{w['slug']}-v{VER}.docx"]
    print(f"\n=== 第{n}篇 → v{VER} ===")
    prev = call("GET", f"{DEP}/{w['prev']}").json()
    cur = str(prev["metadata"].get("version", "")).strip()
    print("   旧记录:", prev.get("doi"), "| version:", cur)
    if cur and vt(cur) >= vt(VER):
        print("   已是更高或同版本，跳过")
        return {"n": n, "skipped": True, "cur": cur, "doi": prev.get("doi")}

    draft = call("POST", f"{DEP}/{w['prev']}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{DEP}/{did}").json()
    print("   新 draft:", did)
    for f in d.get("files", []):
        call("DELETE", f"{DEP}/{did}/files/{f['id']}")
    bucket = d["links"]["bucket"]
    for name in files:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    desc = md.get("description", "") or ""
    if "v3.0（2026-12-04）" not in desc:
        desc = desc.rstrip() + "\n\n---\n" + V3NOTE
    md["description"] = desc
    md["version"] = VER
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi", "doi"]:
        md.pop(k, None)
    call("PUT", f"{DEP}/{did}", json={"metadata": md})
    rec = call("POST", f"{DEP}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"n": n, "doi": rec.get("doi"), "concept": rec.get("conceptdoi"), "version": VER}


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out = []
    for w in WORKS:
        if only and str(w["n"]) != str(only):
            continue
        try:
            out.append(one(w))
        except SystemExit as e:
            print("   跳过（", e, "）")
            out.append({"n": w["n"], "error": str(e)})
        except Exception as e:
            print("   失败:", str(e)[:200])
            out.append({"n": w["n"], "error": str(e)[:300]})
    print("\n=== 汇总 ===")
    for x in out:
        print("  ", x)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
