# -*- coding: utf-8 -*-
"""检查所有作品在 Zenodo 上的关键词数量。"""
import os, time, requests, yaml
API = "https://zenodo.org/api/deposit/depositions"
H = {"Authorization": "Bearer " + os.environ.get("ZENODO_TOKEN","").strip(), "Content-Type": "application/json"}
d = yaml.safe_load(open("papers.yml", encoding="utf-8"))
extra = ["24737082","22176424","22122290","22067163","22699998","22821826","23664767","23758138","24327221"]
todo = []
for w in d["works"]:
    use = str(w.get("doi_version") or w.get("doi") or "")   # 概念 DOI 不是 deposition id，必须用版本 DOI
    if "zenodo" in use.lower():
        todo.append((w["id"], use.split(".")[-1], len(w.get("keywords") or [])))
for x in extra:
    todo.append(("(未收录)", x, None))
print(f"{'id':26s} {'zenodo kw':>9s} {'yml kw':>6s}  标题")
bad=[]
for wid, rid, ymln in todo:
    try:
        r = requests.get(f"{API}/{rid}", headers=H, timeout=60)
        if r.status_code != 200:
            print(f"{wid:26s} {'HTTP '+str(r.status_code):>9s} {str(ymln):>6s}"); continue
        j = r.json(); md = j.get("metadata", {})
        kws = md.get("keywords") or []
        t = md.get("title","")[:40]
        flag = "  ❌" if len(kws) < 5 else ("  ⚠️" if len(kws) < 7 else "")
        print(f"{wid:26s} {len(kws):>9d} {str(ymln):>6s}  {t}{flag}")
        if len(kws) < 7: bad.append((wid, rid, len(kws), t))
    except Exception as e:
        print(f"{wid:26s} ERR {str(e)[:40]}")
    time.sleep(0.3)
print("\n=== 关键词 < 7 条（建议补）===")
for b in bad: print("  ", b)
print("合计", len(bad))
