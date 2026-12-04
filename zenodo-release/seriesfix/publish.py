# -*- coding: utf-8 -*-
"""把论纲四~九篇 Zenodo 描述里的旧系列声明段改为「只写第几篇」。
原地编辑（edit → PUT → publish），不升版、不改 DOI。
"""
import os, re, time
import requests

DEP = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN}
HJ = {**H, "Content-Type": "application/json"}

IDS = [("24813119", "四"), ("24813130", "五"), ("24813143", "六"),
       ("24813153", "七"), ("24813162", "八"), ("24813169", "九")]

CN = "一二三四五六七八九十"

def call(method, url, **kw):
    for i in range(5):
        try:
            r = requests.request(method, url, headers=kw.pop("headers", HJ), timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP", r.status_code, r.text[:150])
        except Exception as e:
            print("   retry", str(e)[:70])
        time.sleep(5)
    raise SystemExit("失败: " + url)

out = []
for rid, cn in IDS:
    print("=" * 40, "第" + cn + "篇", rid)
    call("POST", DEP + "/" + rid + "/actions/edit")
    d = call("GET", DEP + "/" + rid).json()
    md = dict(d["metadata"])
    desc = md.get("description") or ""
    m = re.search(r"<p>[^<]*系列的第([" + CN + r"]+)篇[^<]*</p>", desc)
    if not m:
        print("   未找到旧系列声明段，跳过")
        out.append({"id": rid, "skipped": True})
        continue
    new_p = ("<p>本文是《治水学论纲》第" + m.group(1) + "篇。"
             "系列各篇独立成文、共享同一套核心概念与论证框架。"
             "系列总目见：https://zhishuixue.com/。</p>")
    new_desc = desc[:m.start()] + new_p + desc[m.end():]
    md["description"] = new_desc
    for k in ["dates", "relations", "prereserve_doi", "doi"]:
        md.pop(k, None)
    call("PUT", DEP + "/" + rid, json={"metadata": md})
    rec = call("POST", DEP + "/" + rid + "/actions/publish").json()
    print("   ✅ 已更新 |", rec.get("doi"), "| ver", (rec.get("metadata") or {}).get("version"))
    out.append({"id": rid, "doi": rec.get("doi"), "n": m.group(1)})

print("\n=== 汇总 ===")
for x in out:
    print("  ", x)
