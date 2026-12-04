# -*- coding: utf-8 -*-
"""系列声明修正 v2：单元超时 + 幂等 + 逐篇进度。"""
import os, re, time, sys
import requests

DEP = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
H = {"Authorization": "Bearer " + TOKEN}
HJ = {**H, "Content-Type": "application/json"}
TMO = (10, 45)          # (connect, read)
IDS = [("24813119","四"),("24813130","五"),("24813143","六"),
       ("24813153","七"),("24813162","八"),("24813169","九")]
CN = "一二三四五六七八九十"

def req(method, url, **kw):
    last = None
    for i in range(3):
        try:
            r = requests.request(method, url, headers=kw.pop("headers", HJ), timeout=TMO, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP", r.status_code, r.text[:120], flush=True)
            last = r
        except Exception as e:
            print("   err", type(e).__name__, str(e)[:70], flush=True)
        time.sleep(3)
    return last

for rid, cn in IDS:
    print("-- 第" + cn + "篇", rid, flush=True)
    d = req("GET", DEP + "/" + rid)
    if d is None:
        print("   GET 失败，跳过", flush=True); continue
    d = d.json()
    st = d.get("state")
    if st and st != "done":
        print("   state=" + str(st) + "，先发布草稿", flush=True)
        req("POST", DEP + "/" + rid + "/actions/publish")
        d = req("GET", DEP + "/" + rid).json()
    desc = (d.get("metadata") or {}).get("description") or ""
    m = re.search(r"<p>[^<]*系列的第([" + CN + r"]+)篇[^<]*</p>", desc)
    if not m:
        print("   无旧系列声明段（可能已改），跳过", flush=True); continue
    req("POST", DEP + "/" + rid + "/actions/edit")
    d2 = req("GET", DEP + "/" + rid)
    if d2 is None:
        print("   edit 后 GET 失败", flush=True); continue
    d2 = d2.json()
    md = dict(d2["metadata"]); desc2 = md.get("description") or ""
    m2 = re.search(r"<p>[^<]*系列的第([" + CN + r"]+)篇[^<]*</p>", desc2)
    if not m2:
        print("   已是新段，发布收尾", flush=True)
        req("POST", DEP + "/" + rid + "/actions/publish"); continue
    new_p = ("<p>本文是《治水学论纲》第" + m2.group(1) + "篇。"
             "系列各篇独立成文、共享同一套核心概念与论证框架。"
             "系列总目见：https://zhishuixue.com/。</p>")
    md["description"] = desc2[:m2.start()] + new_p + desc2[m2.end():]
    for k in ["dates","relations","prereserve_doi","doi"]:
        md.pop(k, None)
    if req("PUT", DEP + "/" + rid, json={"metadata": md}) is None:
        print("   PUT 失败", flush=True); continue
    rec = req("POST", DEP + "/" + rid + "/actions/publish")
    print("   ✅", (rec.json().get("doi") if rec else "?"), flush=True)
print("DONE", flush=True)
