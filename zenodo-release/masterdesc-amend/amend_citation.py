# -*- coding: utf-8 -*-
"""母本 v15.0 系列记录简介里的引文作者错字：Zhi, K. → Ning, Kaifeng（原地编辑，不升版）"""
import json
import os
import time

import requests

DEP = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}
RECS = ["22242409", "22225452", "20372186", "20278692"]
WRITABLE = ["title", "upload_type", "publication_type", "publication_date", "description",
            "creators", "keywords", "language", "license", "version", "imprint_publisher",
            "related_identifiers", "access_right", "notes"]
DROP = ("dates", "relations", "prereserve_doi", "doi", "recid", "owners", "status",
        "access_right_category", "resource_type")
BAD = "Zhi, K."
GOOD = "Ning, Kaifeng"


def call(method, url, **kw):
    for i in range(5):
        try:
            r = requests.request(method, url, headers=H, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}", flush=True)
        except Exception as e:
            print(f"   retry {i+1}: {str(e)[:80]}", flush=True)
        time.sleep(4)
    raise SystemExit("请求失败 " + url)


summary = []
for rid in RECS:
    rec = call("GET", f"{DEP}/{rid}").json()
    desc = rec.get("metadata", {}).get("description", "") or ""
    n = desc.count(BAD)
    print(f"[{rid}] 命中 {n} 处；title={rec.get('metadata', {}).get('title', '')[:40]}", flush=True)
    if n == 0:
        summary.append({"rec": rid, "replaced": 0})
        continue
    call("POST", f"{DEP}/{rid}/actions/edit")
    rec2 = call("GET", f"{DEP}/{rid}").json()
    src = rec2.get("metadata", {})
    md = {k: src[k] for k in WRITABLE if src.get(k) is not None}
    md["description"] = (src.get("description", "") or "").replace(BAD, GOOD)
    for k in DROP:
        md.pop(k, None)
    call("PUT", f"{DEP}/{rid}", json={"metadata": md})
    out = call("POST", f"{DEP}/{rid}/actions/publish").json()
    m = out.get("metadata", {})
    print(f"   已改：version={m.get('version')} doi={out.get('doi')} 仍含错字? "
          f"{BAD in (m.get('description') or '')}", flush=True)
    summary.append({"rec": rid, "replaced": n, "version": m.get("version"), "doi": out.get("doi")})

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "amend_result.json"), "w",
          encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
