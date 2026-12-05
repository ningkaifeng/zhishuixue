# -*- coding: utf-8 -*-
"""母本概念记录（20278691）全部版本统一换新简介。原地编辑，不升版。"""
import os, re, time
import requests

DEP = "https://zenodo.org/api/deposit/depositions"
H = {"Authorization": "Bearer " + os.environ.get("ZENODO_TOKEN", "").strip()}
HJ = {**H, "Content-Type": "application/json"}
TMO = (10, 45)
IDS = [("22242409", "v4/latest"), ("22225452", "v3"), ("20372186", "v2"), ("20278692", "v15.0")]

NEW = """<p><strong>这是什么</strong>　治水学（Dynamic Sustenance Theory, DST）的早期综合稿 v15.0 系列（含增补与元辩护版）。</p>
<p><strong>它现在是什么地位</strong>　自 2026 年 12 月起，治水学的理论表述以《治水学论纲》为准（逐篇 Zenodo DOI，系列入口为第一篇：<a href="https://doi.org/10.5281/zenodo.22088570">10.5281/zenodo.22088570</a>）。本记录保留作为<strong>历史文本与方法素材</strong>，不再作为理论表述的权威出处。其中与论纲不一致的表述（如把三浪写成「技术浪／制度浪／思想浪」、把三元写成「三种特征状态」、「国家尺度预留 v16.0」等），一律以论纲与术语母表为准。</p>
<p><strong>它仍然有什么用</strong>　①概念定义库：体系早期把百余条概念逐一写定，是查「某个词最初怎么被定义」的地方；②命题论证的完整链条；③跨尺度诊断模板（个人／组织／国家／文明）的原始形态。作为方法素材与思想史材料，它仍然可读。</p>
<p><strong>要用今天的口径，去哪</strong>　理论主张 → 《治水学论纲》（<a href="https://doi.org/10.5281/zenodo.22088570">10.5281/zenodo.22088570</a> 起）；术语定义 → 《治水学术语谱系表》与《治水学概念层级表（术语母表）》v1.5；英译 → 《治水学核心术语英译标准 v1.3》；诊断落地 → 诊断契约 <a href="https://zhishuixue.com/dst-diagnosis.schema.json">dst-diagnosis.schema.json</a>。全部入口：<a href="https://zhishuixue.com/">https://zhishuixue.com/</a></p>
<p><strong>English</strong>　This is the early comprehensive draft series (v15.0, with supplements and meta-defense) of Dynamic Sustenance Theory. Since December 2026 the authoritative statement of the theory is <em>The DST Outline</em> (per-essay Zenodo DOIs, starting at 10.5281/zenodo.22088570). This record is retained as a historical text and as source material for method, not as the authoritative statement of the theory. Where it differs from the Outline or the current Master Term Table (v1.5), the latter prevails.</p>
<hr>
<p><strong>以下为原始简介（历史文本，保留备查；其中的术语与计划已不适用）</strong></p>
"""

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

for rid, tag in IDS:
    print("==", rid, tag, flush=True)
    d = req("GET", DEP + "/" + rid)
    if d is None:
        continue
    d = d.json()
    if d.get("state") != "done":
        req("POST", DEP + "/" + rid + "/actions/publish")
        d = req("GET", DEP + "/" + rid).json()
    desc = (d.get("metadata") or {}).get("description") or ""
    if "<strong>这是什么</strong>" in desc:
        print("   已是新简介，跳过", flush=True)
        continue
    rest = re.sub(r"<p><strong>说明\(2026-12-01\).*?</p>\s*<p>自 2026 年 12 月起.*?</p>\s*<p>本声明目前仅在此处发布.*?</p>\s*",
                  "", desc, count=1, flags=re.S)
    new_desc = NEW + rest
    if len(new_desc) < 2500 or "English" not in new_desc:
        print("   构造异常 len=%d" % len(new_desc), flush=True)
        continue
    req("POST", DEP + "/" + rid + "/actions/edit")
    d2 = req("GET", DEP + "/" + rid)
    if d2 is None:
        continue
    md = dict(d2.json()["metadata"])
    md["description"] = new_desc
    for k in ["dates", "relations", "prereserve_doi", "doi"]:
        md.pop(k, None)
    if req("PUT", DEP + "/" + rid, json={"metadata": md}) is None:
        print("   PUT 失败", flush=True)
        continue
    rec = req("POST", DEP + "/" + rid + "/actions/publish")
    print("   ✅ len=%d doi=%s" % (len(new_desc), rec.json().get("doi") if rec else "?"), flush=True)
print("DONE", flush=True)
