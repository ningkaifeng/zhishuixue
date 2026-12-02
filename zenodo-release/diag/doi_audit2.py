# -*- coding: utf-8 -*-
"""查指定 DOI 的概念 DOI（用于 papers.yml 之外的老文章）。"""
import os, time, requests
API = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
H = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}
IDS = ["24327222","23758139","23664768","22821827","22699999","22176425","22122291","22067164"]
for rid in IDS:
    try:
        r = requests.get(f"{API}/{rid}", headers=H, timeout=60)
        if r.status_code != 200:
            print(f"{rid}  HTTP {r.status_code}"); continue
        j = r.json()
        md = j.get("metadata", {})
        print(f"{rid}  concept={str(j.get('conceptdoi','')).split('.')[-1]}  ver={md.get('version')}  {md.get('title','')[:46]}")
    except Exception as e:
        print(f"{rid}  ERR {str(e)[:50]}")
    time.sleep(0.3)
