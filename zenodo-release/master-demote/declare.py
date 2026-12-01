# -*- coding: utf-8 -*-
"""
治水学母本（v15.0）降级声明：只在 Zenodo 20372186 的描述最前面加一段。

不改网站、不改术语表、不改 papers.yml —— 声明先行，形式后跟。
流程：定位记录（概念 DOI 20372186 可能不是 deposition id，需探测）→ GET → edit → PUT → publish
不产生新版本、不改 DOI。
"""
import json
import os
import sys
import time

import requests

API = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")

H_AUTH = {"Authorization": "Bearer " + TOKEN}
H_JSON = {**H_AUTH, "Content-Type": "application/json"}

MASTER_DOI = "20372186"

BANNER = (
    "<p><strong style=\"font-size:1.15em\">说明（2026-12-01）：本文为治水学的早期工作底稿。</strong></p>"
    "<p>自 2026 年 12 月起，本体系的理论表述以《治水学论纲》第一至九篇为准（逐篇 Zenodo DOI，"
    "系列起点为第一篇 10.5281/zenodo.22088570）。本文保留作为历史文本与方法素材，"
    "<strong>不再作为理论表述的权威出处</strong>。</p>"
    "<p>本声明目前仅在此处发布——网站与术语表中沿用的旧称（「母本」），将在论纲第十至十二篇完成后统一调整。</p>"
    "<hr>"
)

MARK = "本文为治水学的早期工作底稿"


def call(method, url, **kw):
    headers = kw.pop("headers", H_JSON)
    for i in range(5):
        try:
            r = requests.request(method, url, headers=headers, timeout=120, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print(f"   HTTP {r.status_code} {r.text[:200]}")
            if r.status_code == 404:
                return r
        except Exception as e:
            print(f"   重试 {i + 1}: {str(e)[:80]}")
        time.sleep(4)
    raise SystemExit("请求失败")


def locate():
    """概念 DOI 20372186 可能不对应 deposition id，做小范围探测并按 conceptdoi 校验。"""
    base = int(MASTER_DOI)
    for cand in [base, base + 1, base - 1, base + 2]:
        r = call("GET", f"{API}/{cand}")
        if r.status_code != 200:
            continue
        j = r.json()
        md = j.get("metadata", {})
        title = md.get("title", "")
        concept = str(j.get("conceptdoi") or "").replace("10.5281/zenodo.", "")
        print(f"   探测 {cand}: title={title[:40]} | concept={concept} | state={j.get('state')} | version={md.get('version')}")
        if MASTER_DOI in str(j.get("conceptdoi", "")) or MASTER_DOI in str(j.get("doi", "")):
            return str(cand), j
    return None, None


def main():
    print("=== 定位母本记录 ===")
    did, rec = locate()
    if not did:
        sys.exit("未定位到母本记录（20372186 及其邻号均未命中），需人工确认 deposition id")
    print("   命中:", did, "| doi:", rec.get("doi"), "| state:", rec.get("state"))
    # 版本体检：确认这条是不是概念下的最新版本，否则读者看到的最新版不会有声明
    try:
        pub = requests.get(f"https://zenodo.org/api/records/{did}", timeout=60).json()
        vers = pub.get("versions", {})
        allv = vers.get("hits", {}).get("hits", []) if isinstance(vers, dict) else []
        print(f"   概念 DOI: {pub.get('conceptdoi') or pub.get('conceptrecid')} | 是否最新版 is_latest={pub.get('is_latest')} | 版本数={len(allv)}")
        for v in allv:
            print(f"      - {v.get('id')} | v{v.get('metadata',{}).get('version')} | latest={v.get('is_latest')} | {v.get('metadata',{}).get('publication_date')}")
        if pub.get("is_latest") is False:
            print("   ⚠️ 这条不是最新版本 —— 声明需同时加到最新版本记录上")
    except Exception as e:
        print("   版本体检失败:", str(e)[:80])

    old = rec.get("metadata", {}).get("description", "")
    print("   当前描述长度:", len(old))
    if MARK in old:
        print("   声明已存在，跳过")
        return

    call("POST", f"{API}/{did}/actions/edit")
    d = call("GET", f"{API}/{did}").json()
    md = dict(d["metadata"])
    md["description"] = BANNER + md.get("description", "")
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})
    out = call("POST", f"{API}/{did}/actions/publish").json()
    print("   ✅ 已更新（不产生新版本）:", out.get("doi"), "| version:", out.get("metadata", {}).get("version"))
    print("   新描述长度:", len(out.get("metadata", {}).get("description", "")))


if __name__ == "__main__":
    main()
