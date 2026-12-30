# -*- coding: utf-8 -*-
"""
《四种存续方案：儒道法墨的实践学显影》v1.0 → v1.1（2026-12-30）

概念 DOI 10.5281/zenodo.22699998 不变；版本走 newversion（prev=22699999，v1.0）。
幂等：已是目标版本或更高则跳过。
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
PREV = "22699999"
MARK = "四种存续方案"
FILES = ["Four-Sustenance-Schemes-v1.1.pdf", "Four-Sustenance-Schemes-v1.1.docx"]
NOTE = ("v1.1（2026-12-30）修订：按现行治水学形态修订——①术语：存续单位／系统单位→系统边界，判断结构→结构判断，"
        "中性动能→稳定性动能；②删去排他式表述（「没有人」「第一次」），「这证明了」改「这表明」；"
        "③补四栏体例（显影限度、对话脚注、剩余物、厚度锚点）与失效边界、可证伪条件；"
        "④补互指《不做本体论》v1.3、《命题式与结构式》v2.0。内容判断未改。")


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
    print("=== 儒道法墨 → v" + VER + " ===", flush=True)
    rec = call("GET", DEP + "/" + PREV).json()
    print("   当前:", rec.get("metadata", {}).get("title", "")[:60],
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
    md["description"] = (md.get("description", "") or "") + "\n\n---\n\n**" + NOTE + "**"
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
