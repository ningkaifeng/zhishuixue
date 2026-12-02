# -*- coding: utf-8 -*-
"""补关键词：本质与边界（第一格）——3 条 → 完整关键词。edit 通道，不升版。"""
import os, time, requests
API = "https://zenodo.org/api/deposit/depositions"
H = {"Authorization": "Bearer " + os.environ.get("ZENODO_TOKEN","").strip(), "Content-Type": "application/json"}
DEP_ID = "24737082"
KW = ["本质与边界", "两种知识形态", "第一格", "命题式知识", "结构式知识", "划边界",
      "方法论元层", "本体论克减", "不做本体论", "存续域", "治水学", "认识论",
      "宁凯峰", "essence and boundary", "forms of knowledge", "structural knowledge",
      "propositional knowledge", "methodological meta-level", "boundary demarcation",
      "Dynamic Sustenance Theory"]
def call(m, u, **kw):
    for i in range(4):
        try:
            r = requests.request(m, u, headers=H, timeout=120, **kw)
            if r.status_code in (200,201,202,204): return r
            print(f"  HTTP {r.status_code} {r.text[:150]}")
        except Exception as e: print(f"  retry {i+1}: {str(e)[:60]}")
        time.sleep(4)
    raise SystemExit("失败")
j = call("GET", f"{API}/{DEP_ID}").json()
old = j.get("metadata", {}).get("keywords") or []
print("旧关键词:", old)
if len(old) >= len(KW) - 2:
    print("已足够，跳过"); raise SystemExit(0)
call("POST", f"{API}/{DEP_ID}/actions/edit")
d = call("GET", f"{API}/{DEP_ID}").json()
md = dict(d["metadata"]); md["keywords"] = KW
for k in ["dates","relations","prereserve_doi"]: md.pop(k, None)
call("PUT", f"{API}/{DEP_ID}", json={"metadata": md})
rec = call("POST", f"{API}/{DEP_ID}/actions/publish").json()
print("✅ 已更新:", rec.get("doi"), "| 关键词数:", len(rec.get("metadata",{}).get("keywords",[])), "| version:", rec.get("metadata",{}).get("version"))
