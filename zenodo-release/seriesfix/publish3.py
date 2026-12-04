# -*- coding: utf-8 -*-
"""系列声明改为固定表述（不带篇号）。原地编辑，不升版。"""
import os, re, time
import requests

DEP = "https://zenodo.org/api/deposit/depositions"
H = {"Authorization": "Bearer " + os.environ.get("ZENODO_TOKEN", "").strip()}
HJ = {**H, "Content-Type": "application/json"}
TMO = (10, 45)
IDS = [("24813119","四"),("24813130","五"),("24813143","六"),
       ("24813153","七"),("24813162","八"),("24813169","九")]
CN = "一二三四五六七八九十"
NEW_P = ("<p>本文是《治水学论纲》系列的一篇。"
         "系列各篇独立成文、共享同一套核心概念与论证框架。"
         "系列总目见：https://zhishuixue.com/。</p>")

def req(method, url, **kw):
    for i in range(3):
        try:
            r = requests.request(method, url, headers=kw.pop("headers", HJ), timeout=TMO, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP", r.status_code, r.text[:100], flush=True)
        except Exception as e:
            print("   err", type(e).__name__, str(e)[:60], flush=True)
        time.sleep(3)
    return None

for rid, cn in IDS:
    print("-- 第" + cn + "篇", rid, flush=True)
    d = req("GET", DEP + "/" + rid)
    if d is None:
        continue
    d = d.json()
    if d.get("state") != "done":
        req("POST", DEP + "/" + rid + "/actions/publish")
        d = req("GET", DEP + "/" + rid).json()
    desc = (d.get("metadata") or {}).get("description") or ""
    if re.search(r"<p>本文是《治水学论纲》系列的一篇。", desc):
        print("   已是固定表述，跳过", flush=True); continue
    if not re.search(r"<p>本文是《治水学论纲》第[" + CN + r"]+篇。", desc):
        print("   未找到待改段，跳过", flush=True); continue
    req("POST", DEP + "/" + rid + "/actions/edit")
    d2 = req("GET", DEP + "/" + rid)
    if d2 is None:
        continue
    d2 = d2.json(); md = dict(d2["metadata"]); desc2 = md.get("description") or ""
    new_desc = re.sub(r"<p>本文是《治水学论纲》第[" + CN + r"]+篇。[^<]*</p>", NEW_P, desc2, count=1)
    if new_desc == desc2:
        print("   无变化", flush=True); req("POST", DEP + "/" + rid + "/actions/publish"); continue
    md["description"] = new_desc
    for k in ["dates","relations","prereserve_doi","doi"]:
        md.pop(k, None)
    if req("PUT", DEP + "/" + rid, json={"metadata": md}) is None:
        continue
    rec = req("POST", DEP + "/" + rid + "/actions/publish")
    print("   ✅", rec.json().get("doi") if rec else "?", flush=True)
print("DONE", flush=True)
