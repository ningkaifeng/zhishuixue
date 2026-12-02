# -*- coding: utf-8 -*-
"""
四篇更新（2026-12-02）：
1. 论纲第十篇 v1.0 → v1.1（prev 24735105）
2. 存续域认识论 → v1.2（第八节整节重写：语法锁定不是判断僵化）
3. 本质与边界：两种知识形态的第一格 → v2.0（标题与核心命题全换：本体论对等物 → 第一格）
4. 实践学独立宣言 → v2.0（文明二分收窄、知识形态改结构判断、元知识体系→方法论元层）

策略：能定位到已有记录的一律 newversion（概念 DOI 不变）；定位不到的新建。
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
PUBDATE = "2026-12-02"

ITEMS = [
    {
        "key": "p10", "ver": "1.1",
        "prev": "24735105", "prev_mark": "破局逻辑",
        "title": None,  # 标题不变
        "files": ["DST-Outline-10-Unlocking-Logic-v1.1.pdf",
                  "DST-Outline-10-Unlocking-Logic-v1.1.docx"],
        "note": "本版为正文修订版（v1.1），承接 v1.0 的六部分结构，修订内容见正文。核心判断不变：破局不是解开锁定，是等一个翻译不过去的时刻，并且在那之前，还剩一次机会。",
    },
    {
        "key": "epi", "ver": "1.2",
        "prev": "23056450", "prev_mark": "存续域认识论",
        "title": None,
        "files": ["Epistemology-of-Sustenance-Domain-v1.2.pdf",
                  "Epistemology-of-Sustenance-Domain-v1.2.docx"],
        "note": "一、第八节整节重写：原节推出「语法锁定＝结构判断的僵化」并由此得出「破局＝恢复结构判断的流动」，这处推论跨了层——语法锁定落在相上（系统状态），判断是分析者的动作，两者不在同一位置；现改为否定性澄清：认识论层面的同构到此为止，不得再往下推。二、第十节收束链同步改正为「语法锁定＝相不再跟随失配／破局＝环外出现解释不了的剩余」。三、第十三节「结构的形式化」第三层按第九篇 2.1／3.1 的三步重述。四、术语同步：删去「干预」；「三元的约束配置」改为「三元操作的权重配置」。",
    },
    {
        "key": "essence", "ver": "2.0",
        "prev": None, "prev_mark": "本体论对等物",
        "title": "本质与边界：两种知识形态的第一格——治水学认识论的一个收束",
        "files": ["Essence-and-Boundary-First-Slot-v2.0.pdf",
                  "Essence-and-Boundary-First-Slot-v2.0.docx"],
        "note": "本篇初稿（2026-11-02）主张命题式知识的「本体论对等物」是本质、结构式知识的「本体论对等物」是边界；该主张与《不做本体论》（DOI 10.5281/zenodo.24436102）冲突，且冲突在要害上：初稿把「边界」当成了对象，于是给它配了一个本体论；而治水学的第一格被「划边界」这个动作占据，不是被「边界」这个对象占据——对象需要本体论，动作不需要。v2.0 改动：①标题与核心命题由「本体论对等物」改为「第一格」；②「有另一种本体论范畴——边界」改为「不占这一格」；③「颠覆性」「封顶」「升级为知识论」等处降调，改为「确立它站在哪一层」；④保留初稿全部内容判断（本质与边界的对照、三个学科的例子、四条哲学含义、与存续域认识论的对接）。",
    },
    {
        "key": "decl", "ver": "2.0",
        "prev": "22176425", "prev_mark": "实践学独立宣言",
        "title": None,
        "files": ["Declaration-of-Practical-Learning-v2.0.pdf",
                  "Declaration-of-Practical-Learning-v2.0.docx"],
        "note": "本文写于 2026-08-30，是这套框架最早的公开表述。v2.0 把三个月来被后续文本取代的五处一并改入：①「西方哲学 vs 中华文明」的二分收窄为「人类知识的两条平行提问方向」——结构式知识不是中华文明独有；②实践学的知识形态由「系统论、控制论、动态演化论」改为结构判断的具体形态（三浪三元、体相关系、语法锁定），见第五至第十篇；③「元知识体系」精确为「方法论元层」——实践学不占本体论这一格，它占的是上一层；④「效验」细化为三重检验：可传承性四问、换承载物测试、失效边界三判据；⑤修正原稿「性质声明：」重字。原稿骨架与断言全部保留。",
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
    # 搜索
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
        if f"v{it['ver']}" not in str(md.get("description", ""))[:4000] or True:
            kept = md.get("description", "")
            md["description"] = kept + f"\n\n---\n\n**v{it['ver']} 修订（2026-12-02）** {it['note']}"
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

    # 新建
    print("   未找到已有记录，新建")
    meta = {"metadata": {
        "title": it["title"] or it["prev_mark"],
        "upload_type": "publication", "publication_type": "preprint",
        "publication_date": PUBDATE,
        "description": f"{it['note']}",
        "creators": [{"name": "Ning, Kaifeng", "affiliation": "Independent Researcher",
                      "orcid": "0009-0001-4414-6058"}],
        "keywords": ["治水学", "认识论", "宁凯峰"],
        "language": "zho", "license": "cc-by-4.0", "version": it["ver"],
        "imprint_publisher": "Zenodo",
        "related_identifiers": [
            {"identifier": "10.5281/zenodo.24436102", "relation": "references",
             "resource_type": "publication-preprint"},
            {"identifier": "https://zhishuixue.com/", "relation": "isSupplementTo",
             "resource_type": "publication-other"}],
    }}
    r = requests.post(DEP, headers=H, data=json.dumps(meta), timeout=180)
    if r.status_code not in (200, 201):
        print("   创建失败:", r.status_code, r.text[:200]); raise SystemExit(1)
    dep = r.json(); nid = dep["id"]; bucket = dep["links"]["bucket"]
    print("   新 deposition:", nid)
    for name in it["files"]:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")
    out = call("POST", f"{DEP}/{nid}/actions/publish").json()
    print("   ✅ 已发布:", out.get("doi"), "| concept:", out.get("conceptdoi"))
    return {"key": it["key"], "doi": out.get("doi"), "concept": out.get("conceptdoi")}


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
