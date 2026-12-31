# -*- coding: utf-8 -*-
"""
结构概念集（SCS）v1.0 → v1.1（2026-12-31）：新增 Batch 2 — SCS-0011–SCS-0020

概念 DOI 10.5281/zenodo.25265529 不变；版本走 newversion（prev=25265530，v1.0）。
幂等：已是 1.1 或更高则跳过。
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
PUBDATE = "2026-12-31"
VER = "1.1"
PREV = "25265530"
MARK = "Structural Concept Set"
TITLE = "Structural Concept Set (SCS) — Concept Cards, Batch 1–2 (SCS-0001–SCS-0020)"
FILES = ["Structural-Concept-Set-Batch-1-2-v1.1.pdf", "Structural-Concept-Set-Batch-1-2-v1.1.docx",
         "scs-cards.jsonl", "scs-longphrases.jsonl", "scs-index.json", "README.md"]
B2_EN = ["manufactured trust", "loss redirection", "incidental gain", "reconnaissance probe",
         "legitimacy grafting", "dislodging lure", "strategic loosening", "bait matching",
         "hub strike", "supply severance"]
B2_ZH = ["制造信任", "损失改道", "顺手取利", "试探侦察", "名号嫁接", "引离依托", "主动松手",
         "诱饵匹配", "枢纽打击", "切断供给"]
NOTE = ("v1.1（2026-12-31）：新增 Batch 2 —— SCS-0011 至 SCS-0020 共十张（v0.5），合集 20 张（Batch 1–2）；"
        "文件随新版重出（PDF 62 页 / DOCX / scs-cards.jsonl / scs-longphrases.jsonl / scs-index.json / README.md）。\n\n"
        "v1.1 (2026-12-31): Batch 2 added — SCS-0011 to SCS-0020 (ten more concept cards, v0.5); "
        "20 cards in total (Batch 1–2). All files regenerated for the merged set.")


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def call(method, url, **kw):
    headers = kw.pop("headers", H)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP %d %s" % (r.status_code, r.text[:200]), flush=True)
        except Exception as e:
            print("   retry %d: %s" % (i + 1, str(e)[:70]), flush=True)
        time.sleep(4)
    raise SystemExit("请求失败")


def main():
    print("=== SCS → v" + VER + " ===", flush=True)
    rec = call("GET", DEP + "/" + PREV).json()
    print("   当前:", rec.get("metadata", {}).get("title", "")[:70],
          "| ver=", rec.get("metadata", {}).get("version"), "| state=", rec.get("state"), flush=True)
    if MARK not in rec.get("metadata", {}).get("title", ""):
        raise SystemExit("标题不含标识，终止")
    cur = str(rec.get("metadata", {}).get("version", "")).strip()
    if cur.startswith(VER):
        print("   已是目标版本，跳过", flush=True)
        return {"skipped": True}
    if cur and vt(cur) > vt(VER):
        print("   当前版本更高，跳过", flush=True)
        return {"skipped": True, "reason": "higher"}

    draft = call("POST", DEP + "/" + PREV + "/actions/newversion").json()
    nid = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", DEP + "/" + nid).json()
    print("   新 draft:", nid, flush=True)
    for f in d.get("files", []):
        call("DELETE", DEP + "/" + nid + "/files/" + f["id"])
    bucket = d["links"]["bucket"]
    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", bucket + "/" + quote(name), headers=BIN, data=data)
        print("   ↑ " + name + " " + str(len(data)) + " B", flush=True)

    md = dict(d["metadata"])
    md["title"] = TITLE
    md["description"] = (md.get("description", "") or "") + "\n\n---\n\n" + NOTE
    kw = list(md.get("keywords") or [])
    for k in B2_EN + B2_ZH:
        if k not in kw:
            kw.append(k)
    md["keywords"] = kw
    md["version"] = VER
    md["publication_date"] = PUBDATE
    for k in ("dates", "relations", "prereserve_doi"):
        md.pop(k, None)
    call("PUT", DEP + "/" + nid, json={"metadata": md})
    out = call("POST", DEP + "/" + nid + "/actions/publish").json()
    print("   已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"), flush=True)
    res = {"id": nid, "doi": out.get("doi"), "concept": out.get("conceptdoi"), "version": VER}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
