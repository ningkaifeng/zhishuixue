# -*- coding: utf-8 -*-
"""
《治水文明与模式连续性》v1.2 → v1.3（2026-12-14）

对外版本号 v1.3（理论库内部为 v1.7，内部号不对外）。
概念 DOI 10.5281/zenodo.25111550 不变。
本版：按评审意见落实十二处 + 排版（标题样式 / 页码域 / 索引页码重算）。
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
PUBDATE = "2026-12-14"

VER = "1.3"
PREV = "25177334"
MARK = "治水文明与模式连续性"
FILES = ["ModesContinuity-v1.3.pdf", "ModesContinuity-v1.3.docx"]
NOTE = (
    "v1.3（2026-12-14）修订：按评审意见逐条落实十二处，并完成排版层改造。"
    "定稿阻塞五项——①扉页版本与日期；②「守护连续性的是外来统治者还是本地士人」改为「守护主体由哪些群体共同构成」；"
    "③「异族入主」改为「由少数民族建立的政权」；④识别卡版本号同步至 v1.3，并把误引的「位置闸」改为「先看边界」的判法；"
    "⑤参考文献补五条：方诗铭《中国历史纪年表》、何炳棣、阿瑟（W. Arthur Lewis 类经济发展论述所据）、Robert McC. Adams、Karl Butzer。"
    "口径五项——⑥清除部名残留（「第二部第十七章」→「第十七章」）；⑦「第五个」两处统一为三类，补「被引导的原料」这一漏项；"
    "⑧黄炎培一段改为「关于如何跳出这一周期率，以党的历史决议和党中央权威定论为准；本章只在结构层借用这个问法」；"
    "⑨新清史改为「若采其描述层面的部分观察」；⑩第十七章补入费孝通「中华民族多元一体格局」的正文引用。"
    "排版两项——⑪章级/节级标题改用 Word 标题样式（Heading 1／2，导航窗格可用）；⑫页脚插入页码域，"
    "索引 56 行页码按新版逐页重算并与正文页脚数字对齐。"
    "成品 156 页（正文 1–150、参考文献 150 起、索引 151–156），无空白页。"
    "仍有两项待办、不影响正文定稿：目录（TOC）需在 Word 中一键生成；五处外篇 DOI 与五处版本号标「见官网／版本待核」，待补齐后另版更新。"
)


def vt(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit()) or (0,)


def call(method, url, **kw):
    headers = kw.pop("headers", H)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"   重试 {i+1}: {str(e)[:70]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def locate():
    b = int(PREV)
    for c in (str(b), str(b + 1), str(b - 1)):
        r = call("GET", f"{DEP}/{c}")
        if r.status_code != 200:
            continue
        j = r.json()
        t = j.get("metadata", {}).get("title", "")
        if MARK in t:
            print(f"   命中 {c}: {t[:40]} | state={j.get('state')} | ver={j.get('metadata',{}).get('version')}")
            return c, j
    print("   按标题搜索")
    s = requests.get(DEP, headers=H, params={"q": MARK, "size": 20}, timeout=120).json()
    for h in (s.get("hits", {}).get("hits", []) if isinstance(s, dict) else []):
        t = h.get("metadata", {}).get("title", "")
        if MARK in t:
            print(f"   搜索命中 {h['id']}: {t[:40]} | ver={h.get('metadata',{}).get('version')}")
            return str(h["id"]), h
    return None, None


def main():
    print(f"=== 模式连续性 → v{VER} ===")
    did, rec = locate()
    if not did:
        print("   未找到原始记录，终止")
        raise SystemExit(2)

    cur = str(rec.get("metadata", {}).get("version", "")).strip()
    if cur.startswith(VER):
        print("   已是目标版本，跳过"); return {"skipped": True}
    if cur and vt(cur) > vt(VER):
        print(f"   当前 {cur} 更高，跳过"); return {"skipped": True, "reason": "higher"}

    draft = call("POST", f"{DEP}/{did}/actions/newversion").json()
    nid = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{DEP}/{nid}").json()
    print("   新 draft:", nid)
    for f in d.get("files", []):
        call("DELETE", f"{DEP}/{nid}/files/{f['id']}")
    bucket = d["links"]["bucket"]
    for name in FILES:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    md["description"] = md.get("description", "") + f"\n\n---\n\n**v{VER} 修订（{PUBDATE}）** {NOTE}"
    md["version"] = VER
    md["publication_date"] = PUBDATE
    for k in ("dates", "relations", "prereserve_doi"):
        md.pop(k, None)
    call("PUT", f"{DEP}/{nid}", json={"metadata": md})
    out = call("POST", f"{DEP}/{nid}/actions/publish").json()
    print("   ✅ 已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"))
    res = {"id": nid, "doi": out.get("doi"), "concept": out.get("conceptdoi"), "version": VER}
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
