# -*- coding: utf-8 -*-
"""
《命题式与结构式：人类知识形态的另一种读法》v1.0 → v2.0（2026-12-12）

概念 DOI 不变（10.5281/zenodo.23609362），版本走 newversion。
幂等：目标版本已达则跳过；高于目标也跳过（防倒退）。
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
PUBDATE = "2026-12-12"

ITEMS = [
    {
        "key": "mingti", "ver": "2.0",
        "prev": "23609363", "prev_mark": "命题式与结构式",
        "title": None,  # 标题不变
        "files": ["Mingti-v2.0.pdf", "Mingti-v2.0.docx"],
        "note": "v2.0（2026-12-12）三处改动：①原第五节「AI 时代的显影」改造为「第三层 机器：能表征，不能执行」——删去时代判断，只保留观察，并把区分收窄为「机器能表征、能复述结构式，但不能在给定边界后自己完成一次结构判断」；②新增第六至八节：两端的价格结构（命题式边际成本趋零、结构式边际成本不趋零）、一次条件推演（自洽免费、判定收费；变的不是真值的价格，是「声称」与「验证」之间的价差）、以及这个入口自带的四条护栏（可识别不等于正当／边界不能由承受方之外的人单方锁定／显影是镜子不是秤／防火墙在实践闭环）；③结语相应改写，并声明第六至八节是条件推演而非预言。前五节的再描述性质不变，分叉的判断不变。",
    },
]


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def call(method, url, **kw):
    headers = kw.pop("headers", H)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:160]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:70]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def locate(it):
    """先按 prev 探测；探测不到就按标题关键词搜索。"""
    cands = []
    if it["prev"]:
        b = int(it["prev"])
        cands = [str(b), str(b + 1), str(b - 1)]
    for c in cands:
        r = call("GET", f"{DEP}/{c}")
        if r.status_code != 200:
            continue
        j = r.json()
        t = j.get("metadata", {}).get("title", "")
        if it["prev_mark"] in t:
            print(f"   命中 {c}: {t[:44]} | state={j.get('state')} | ver={j.get('metadata',{}).get('version')}")
            return c, j
    print(f"   按关键词搜索: {it['prev_mark']}")
    s = requests.get(f"{DEP}", headers=H, params={"q": it["prev_mark"], "size": 20}, timeout=120).json()
    for h in (s.get("hits", {}).get("hits", []) if isinstance(s, dict) else []):
        t = h.get("metadata", {}).get("title", "")
        if it["prev_mark"] in t:
            print(f"   搜索命中 {h['id']}: {t[:44]} | ver={h.get('metadata',{}).get('version')}")
            return str(h["id"]), h
    return None, None


def run(it):
    print(f"\n=== {it['key']} → v{it['ver']} ===")
    did, rec = locate(it)
    if did:
        cur = str(rec.get("metadata", {}).get("version", "")).strip()
        if cur.startswith(it["ver"]):
            print("   已是目标版本，跳过"); return {"key": it["key"], "skipped": True}
        if cur and vt(cur) > vt(it["ver"]):
            print(f"   当前 {cur} 更高，跳过"); return {"key": it["key"], "skipped": True, "reason": "higher"}
        draft = call("POST", f"{DEP}/{did}/actions/newversion").json()
        nid = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
        d = call("GET", f"{DEP}/{nid}").json()
        print("   新 draft:", nid)
        for f in d.get("files", []):
            call("DELETE", f"{DEP}/{nid}/files/{f['id']}")
        bucket = d["links"]["bucket"]
        for name in it["files"]:
            data = open(os.path.join(HERE, name), "rb").read()
            call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
            print(f"   ↑ {name} {len(data)} B")
        md = dict(d["metadata"])
        kept = md.get("description", "")
        md["description"] = kept + f"\n\n---\n\n**v{it['ver']} 修订（{PUBDATE}）** {it['note']}"
        if it["title"]:
            md["title"] = it["title"]
        md["version"] = it["ver"]
        md["publication_date"] = PUBDATE
        for k in ["dates", "relations", "prereserve_doi"]:
            md.pop(k, None)
        call("PUT", f"{DEP}/{nid}", json={"metadata": md})
        out = call("POST", f"{DEP}/{nid}/actions/publish").json()
        print("   ✅ 已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"))
        return {"key": it["key"], "doi": out.get("doi"), "concept": out.get("conceptdoi")}

    print("   未找到已有记录，终止（本篇必须先有 v1.0）")
    raise SystemExit(2)


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    res = []
    for it in ITEMS:
        if only and it["key"] != only:
            continue
        res.append(run(it))
    print("\n=== 汇总 ===")
    for x in res:
        print("  ", x)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
