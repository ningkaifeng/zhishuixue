# -*- coding: utf-8 -*-
"""第三篇（24813098）摘要同步：存在论工作假设 → 关于系统同一性的工作假设。原地编辑。"""
import os, re, time
import requests

DEP = "https://zenodo.org/api/deposit/depositions"
H = {"Authorization": "Bearer " + os.environ.get("ZENODO_TOKEN", "").strip()}
HJ = {**H, "Content-Type": "application/json"}
TMO = (10, 45)
RID = "24813098"
OLD = "本文提出一个存在论工作假设"
NEW = "本文提出一个关于系统同一性的工作假设"


def req(m, u, **kw):
    for i in range(3):
        try:
            r = requests.request(m, u, headers=kw.pop("headers", HJ), timeout=TMO, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP", r.status_code, r.text[:120], flush=True)
        except Exception as e:
            print("   err", type(e).__name__, str(e)[:60], flush=True)
        time.sleep(3)
    return None


d = req("GET", DEP + "/" + RID)
if d is None:
    raise SystemExit("GET 失败")
d = d.json()
desc = (d.get("metadata") or {}).get("description") or ""
print("len", len(desc), "| 含旧句:", OLD in desc, flush=True)
if OLD not in desc:
    print("无需改", flush=True)
    raise SystemExit(0)

req("POST", DEP + "/" + RID + "/actions/edit")
d2 = req("GET", DEP + "/" + RID)
if d2 is None:
    raise SystemExit("edit 后 GET 失败")
md = dict(d2.json()["metadata"])
md["description"] = (md.get("description") or "").replace(OLD, NEW)
for k in ["dates", "relations", "prereserve_doi", "doi"]:
    md.pop(k, None)
if req("PUT", DEP + "/" + RID, json={"metadata": md}) is None:
    raise SystemExit("PUT 失败")
rec = req("POST", DEP + "/" + RID + "/actions/publish")
print("✅ published", rec.json().get("doi") if rec else "?", flush=True)
