# -*- coding: utf-8 -*-
"""
《存在与存续：元分界宣言（中英双语）》v1.0 → v1.1（2026-12-30）

概念 DOI 10.5281/zenodo.23981176 不变；版本走 newversion（prev=23981177，v1.0）。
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
PUBDATE = "2026-12-30"
VER = "1.1"
PREV = "23981177"
MARK = "Existence and Sustenance"
FILES = ["Meta-Demarcation-Declaration-v1.1.md"]
NOTE = ("v1.1（2026-12-30）修订：① 一处强断言软化（「从未」→「长期未」；英文 never → has long left … unestablished）；"
        "② 判据引名订正（《实践学显影判据 v1.0》→《结构显影的判据》v1.0）；"
        "③ 新增两段——**不占本体论这一格**（见《不做本体论》v1.3）、**两域之间是辨认度切换，不是阶段更替**（见《形态短注》v1.1）。\n\n"
        "v1.1 (2026-12-30): (1) one over-strong claim softened; (2) the cited title of the criteria corrected; "
        "(3) two clarifications added — the theory does not occupy the ontological tier; the relation between the two domains "
        "is a shift in granularity of recognition, not a succession of stages.")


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
    print("=== 元分界宣言 → v" + VER + " ===", flush=True)
    g = call("GET", DEP + "/" + PREV)
    rec = g.json()
    print("   当前:", rec.get("metadata", {}).get("title", "")[:60], "| ver=", rec.get("metadata", {}).get("version"),
          "| state=", rec.get("state"), flush=True)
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
    md["description"] = (md.get("description", "") or "") + "\n\n---\n\n**v" + VER + " 修订（" + PUBDATE + "）** " + NOTE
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
