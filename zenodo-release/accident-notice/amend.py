# -*- coding: utf-8 -*-
"""在 5 条「2026-12-31 误触发」的 Zenodo 记录描述开头加声明（只改 description，不动文件、版本号、DOI）。
幂等：已含「操作失误误发」则跳过。"""
import json
import os
import time

import requests

DEP = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("缺少 ZENODO_TOKEN")
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}

WRITABLE = ["title", "upload_type", "publication_type", "publication_date", "description",
            "creators", "keywords", "language", "license", "version", "imprint_publisher",
            "related_identifiers", "access_right", "notes"]
DROP = ("dates", "relations", "prereserve_doi", "doi", "recid", "owners", "status",
        "access_right_category", "resource_type")

MARK = "操作失误误发"


def notice_dup(work, cur, latest_ver, latest_doi, concept_doi):
    return (
        '<p style="border-left:3px solid #c00000;padding:6px 10px;background:#fff5f5;">'
        '<strong>⚠️ 本记录为 2026-12-31 操作失误误发的重复记录（' + work + ' ' + cur +
        '），请勿引用。</strong><br>'
        '本文最新版本为 <strong>' + latest_ver + '</strong>：'
        '<a href="https://doi.org/' + latest_doi + '">' + latest_doi + '</a>'
        '（概念 DOI：<a href="https://doi.org/' + concept_doi + '">' + concept_doi + '</a>）。<br>'
        '<strong>⚠️ This record was published by mistake on 2026-12-31 (an unintended re-run of a '
        'one-off publishing workflow) and is a duplicate — please do not cite it.</strong> '
        'The latest version is ' + latest_ver + ': https://doi.org/' + latest_doi +
        ' (concept DOI: ' + concept_doi + ').</p>\n'
    )


NOTICE_TOOLKIT = (
    '<p style="border-left:3px solid #c00000;padding:6px 10px;background:#fff5f5;">'
    '<strong>⚠️ 本记录为 2026-12-31 操作失误误发的重复记录（因一次性发布脚本被误触发而新建的独立条目），'
    '请勿引用。</strong><br>'
    '《通用结构语法 · 工具包 v1.0》的正确记录：'
    '<a href="https://doi.org/10.5281/zenodo.24327222">10.5281/zenodo.24327222</a>'
    '（概念 DOI：<a href="https://doi.org/10.5281/zenodo.24327221">10.5281/zenodo.24327221</a>）。<br>'
    '<strong>⚠️ This record was created by mistake on 2026-12-31 (an unintended re-run of a '
    'one-off publishing workflow) — please do not cite it.</strong> '
    'The correct record is https://doi.org/10.5281/zenodo.24327222 '
    '(concept DOI: 10.5281/zenodo.24327221).</p>\n'
)

TARGETS = [
    {"id": "25831612", "notice": notice_dup("治水学论纲·第一篇", "v2.0", "v2.1",
                                            "10.5281/zenodo.24643143", "10.5281/zenodo.22088570")},
    {"id": "25831629", "notice": notice_dup("治水学论纲·第二篇", "v2.0", "v2.1",
                                            "10.5281/zenodo.24643149", "10.5281/zenodo.22783959")},
    {"id": "25831656", "notice": notice_dup("治水学论纲·第三篇", "v2.0", "v2.1",
                                            "10.5281/zenodo.24643150", "10.5281/zenodo.22785124")},
    {"id": "25831609", "notice": notice_dup("不做本体论", "v1.2", "v1.3",
                                            "10.5281/zenodo.24643934", "10.5281/zenodo.24436102")},
    {"id": "25831616", "notice": NOTICE_TOOLKIT},
]


def call(method, url, **kw):
    for i in range(5):
        try:
            r = requests.request(method, url, headers=H, timeout=180, **kw)
            if r.status_code in (200, 201, 202, 204):
                return r
            print("   HTTP " + str(r.status_code) + " " + r.text[:200], flush=True)
        except Exception as e:
            print("   retry " + str(i + 1) + ": " + str(e)[:80], flush=True)
        time.sleep(5)
    raise RuntimeError("请求失败 " + url)


out = []
for t in TARGETS:
    rid = t["id"]
    try:
        g = call("GET", DEP + "/" + rid)
        md0 = g.json().get("metadata", {})
        desc0 = md0.get("description") or ""
        if MARK in desc0:
            out.append({"id": rid, "status": "already"})
            print("[" + rid + "] 已有声明，跳过", flush=True)
            continue
        call("POST", DEP + "/" + rid + "/actions/edit")
        rec = call("GET", DEP + "/" + rid).json()
        src = rec.get("metadata", {})
        md = {k: src[k] for k in WRITABLE if src.get(k) is not None}
        md["description"] = t["notice"] + desc0
        for k in DROP:
            md.pop(k, None)
        call("PUT", DEP + "/" + rid, json={"metadata": md})
        pub = call("POST", DEP + "/" + rid + "/actions/publish").json()
        d2 = pub.get("metadata", {}).get("description") or ""
        ok = MARK in d2[:400]
        out.append({"id": rid, "status": "amended", "ok_prefix": ok,
                    "doi": pub.get("doi"), "version": pub.get("metadata", {}).get("version")})
        print("[" + rid + "] amended ok_prefix=" + str(ok) + " version=" +
              str(pub.get("metadata", {}).get("version")), flush=True)
    except Exception as e:
        out.append({"id": rid, "status": "error", "err": str(e)[:200]})
        print("[" + rid + "] ERROR " + str(e), flush=True)
    time.sleep(1)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "amend_result.json"), "w",
          encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
