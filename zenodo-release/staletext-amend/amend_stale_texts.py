# -*- coding: utf-8 -*-
"""批量清理 Zenodo 记录描述里的过时文字（只改 description，不动文件、版本号、DOI）：
  1)「术语母表 98 条」→「术语母表（条数见 zhishuixue.com/terms.json）」
  2)「该系列由38篇独立论文组成」→ 加「（当前已发布至第 10 篇…）」
  3) 旧 QQ 邮箱 → ning@zhishuixue.com
   幂等：已改过的记录再跑不命中、直接跳过。概念记录若无独立 deposition 会返回 404 并记 skipped。"""
import collections
import json
import os
import time

import requests

DEP = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}

IDS = ("20278691,20278692,20372186,21753086,21897464,21897465,22008331,22008333,22009626,"
       "22009627,22067163,22067164,22088571,22122290,22122291,22176424,22176425,22225452,"
       "22242409,22301914,22301915,22304514,22304515,22659485,22659486,22698810,22698811,"
       "22699998,22699999,22783960,22785562,22785725,22785849,22789922,22789923,22795173,"
       "22795174,22805433,22805434,22821826,22821827,22821895,22821896,22842960,22842961,"
       "22884352,22884353,23056449,23056450,23113642,23185395,23185396,23328738,23328739,"
       "24643153,24688711,24688718,24688723,24688727,24702631,24702636,24733453,24733454,"
       "24733456,24733461,24735103,24737076,24737087,24813119,24813130,24813143,24813153,"
       "24813162").split(",")

REPL = [
    ("术语母表 98 条", "术语母表（条数见 zhishuixue.com/terms.json）"),
    ("该系列由38篇独立论文组成", "该系列由 38 篇独立论文组成（当前已发布至第 10 篇，其余陆续发布；总目见 zhishuixue.com）"),
    ("357693700@qq.com", "ning@zhishuixue.com"),
]
WRITABLE = ["title", "upload_type", "publication_type", "publication_date", "description",
            "creators", "keywords", "language", "license", "version", "imprint_publisher",
            "related_identifiers", "access_right", "notes"]
DROP = ("dates", "relations", "prereserve_doi", "doi", "recid", "owners", "status",
        "access_right_category", "resource_type")


def call(method, url, **kw):
    for i in range(5):
        try:
            r = requests.request(method, url, headers=H, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP " + str(r.status_code) + " " + r.text[:160], flush=True)
        except Exception as e:
            print("   retry " + str(i + 1) + ": " + str(e)[:80], flush=True)
        time.sleep(4)
    raise RuntimeError("请求失败 " + url)


out = []
for rid in IDS:
    try:
        g = requests.get(DEP + "/" + rid, headers=H, timeout=60)
        if g.status_code == 404:
            out.append({"id": rid, "status": "no-deposition-404"})
            print("[" + rid + "] 404 跳过", flush=True)
            continue
        if g.status_code != 200:
            out.append({"id": rid, "status": "get-%d" % g.status_code})
            print("[" + rid + "] GET " + str(g.status_code), flush=True)
            continue
        desc = (g.json().get("metadata", {}).get("description") or "")
        hits = {a: desc.count(a) for a, _ in REPL if a in desc}
        if not hits:
            out.append({"id": rid, "status": "clean"})
            continue
        call("POST", DEP + "/" + rid + "/actions/edit")
        rec = call("GET", DEP + "/" + rid).json()
        src = rec.get("metadata", {})
        md = {k: src[k] for k in WRITABLE if src.get(k) is not None}
        d = src.get("description", "") or ""
        for a, b in REPL:
            d = d.replace(a, b)
        md["description"] = d
        for k in DROP:
            md.pop(k, None)
        call("PUT", DEP + "/" + rid, json={"metadata": md})
        pub = call("POST", DEP + "/" + rid + "/actions/publish").json()
        left = [a for a, _ in REPL if a in (pub.get("metadata", {}).get("description") or "")]
        out.append({"id": rid, "status": "amended", "hits": hits, "left": left,
                    "doi": pub.get("doi"), "version": pub.get("metadata", {}).get("version")})
        print("[" + rid + "] amended " + json.dumps(hits, ensure_ascii=False) + " left=" + str(left), flush=True)
    except Exception as e:
        out.append({"id": rid, "status": "error", "err": str(e)[:200]})
        print("[" + rid + "] ERROR " + str(e), flush=True)
    time.sleep(1)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "amend_result.json"), "w",
          encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(collections.Counter(x["status"] for x in out), flush=True)
