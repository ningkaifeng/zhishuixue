# -*- coding: utf-8 -*-
"""
治水学论纲 第六~九篇 v2.1：2026-12-01 定稿轮 newversion 发布。

背景：知识库「治水学论纲·十篇」中第六~九篇于 2026-12-01 完成修订（v2.0 定稿，
标注日期 2026-12-01）。Zenodo 上的 v2.0（2026-11-30 发布）是顺延标签、内容为
修订前的版本。本通道将这四篇按知识库定稿重新发布为 v2.1。

各篇修订要点（据篇首《本篇修订说明》）：

- 第六篇：撤回「干预」一词与全部四步破局路径（破局归第十篇）；撤回对母本的
  全部引用；体相口径改为理论层三态（三元特征的三型），删除五态表述；三元操作
  与三元特征分层明确化；锁定判定按第九篇口径重写（形态＋时机＋病理三步）；
  系列声明网址改为 zhishuixue.com；删除正文末尾重复篇名行。
- 第七篇：统一体相定义（体＝动力-规则协同的内在结构，非动力层）；「特征层」
  全篇改为「相」，副标题同步改为「体与相的生成耦合」；理论层只有三态；5.4 由
  「破局路径」改为「三种锁定各自的机制」；撤回「干预」一词；撤回母本引用；
  「语法锁定是结构判断」改为「结构状态」。
- 第八篇：修正 0.4「动力-规则-特征-共生」为「动力-规则-共生」；响应缺口判据
  统一为「超过承受窗口」；理论层只有三态；撤回「干预」一词；撤回母本引用；
  「规则层由三种机制构成」改为「三种操作」；「语法锁定是结构判断」改为「结构状态」。
- 第九篇：新增 2.0 节「型只修饰特征，不修饰系统」；重写 2.1 定义（三个必须同时
  成立的限定）；重写 2.2 本质（耦合停止工作：看的不是权重高低，是权重还动没动）；
  新增 2.6 节「这个概念的效力：诊断类型，不是真值判断」；1.5 判据改为「调整是否
  还能生效」（行为观察而非结果评价）。

策略：newversion（概念 DOI 不变）；文件全换（PDF + DOCX）；显式写入新标题与
新摘要；保留原 description 全史，追加 v2.1 段；幂等（已是 v2.1 跳过）。
"""
import json
import os
import sys
from urllib.parse import quote

import requests

API = "https://zenodo.org/api/deposit/depositions"
TOKEN = os.environ.get("ZENODO_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 ZENODO_TOKEN")

H_AUTH = {"Authorization": "Bearer " + TOKEN}
H_JSON = {**H_AUTH, "Content-Type": "application/json"}
BIN = {**H_AUTH, "Content-Type": "application/octet-stream"}

HERE = os.path.dirname(os.path.abspath(__file__))
PUBDATE = "2026-12-02"
VER = "2.1"

PAPERS = [
    {
        "key": "p6",
        "prev": "24688718",          # 第六篇 v2.0
        "label": "第六篇·三元互斥穷尽",
        "title": "治水学论纲·第六篇：三元互斥穷尽——规则约束的三种元操作",
        "files": ["DST-Outline-6-Three-Operations-Exhaustive-v2.1.pdf",
                  "DST-Outline-6-Three-Operations-Exhaustive-v2.1.docx"],
        "abstract": "本文提出规则约束的三种元操作——源头改造（疏浚）、底线守护（方舟）、共识凝聚（祭祀）——并证明三者互斥且穷尽。"
                    "本文证明：同一规则操作在同一时间的主导意图只能属于三类之一，其可观测代理是资源流向；不存在第四种作用对象；"
                    "学习、奖惩、规划等复杂操作均可归约为三元的组合。本文进一步论证三元操作与三浪的体相关系——三浪是动力层，"
                    "三元操作是规则层，三元特征构成相；体是动力-规则协同的内在结构，相是这一结构呈现出的特征状态。"
                    "本文与奥斯特罗姆制度理论、帕森斯AGIL框架、路径依赖理论进行对话，并在个人、组织、国家、文明四个尺度上展示框架的经验可及性。",
        "note": "撤回「干预」一词与全部四步破局路径（破局归第十篇）；撤回对母本的全部引用；体相口径改为理论层三态"
                "（三元特征的三型），删除五态表述；三元操作与三元特征分层明确化；锁定判定按第九篇口径重写"
                "（形态＋时机＋病理三步，须在失配已变之后仍然保持）；系列声明网址改为 zhishuixue.com；删除正文末尾重复篇名行。",
    },
    {
        "key": "p7",
        "prev": "24688723",          # 第七篇 v2.0
        "label": "第七篇·体相关系",
        "title": "治水学论纲·第七篇：体相关系——体与相的生成耦合",
        "files": ["DST-Outline-7-Ti-Xiang-Correlation-v2.1.pdf",
                  "DST-Outline-7-Ti-Xiang-Correlation-v2.1.docx"],
        "abstract": "本文提出并论证体相关系——体与相之间的生成耦合关系。本文表明：三元特征不是与三浪并列的另一套动力，"
                    "而是三浪被规则约束引导后呈现出的特征状态。体是动力-规则协同的内在结构，相是这一结构呈现出的特征状态。"
                    "动力是“是什么”，特征是“动力被管成了什么样”。本文进一步论证：三元特征的结构性失衡不能直接通过"
                    "“调整三元特征”来修复——因为特征的结构性状态不是可直接调整的，它是被生成的。必须追溯到三浪的失配，"
                    "调整规则约束引导的配置，进而改变三元特征。这是治水学诊断逻辑的核心机制：从相往动力层追，再看规则配置动没动。"
                    "本文论证体相耦合的三种模式——匹配、失配、锁定——并揭示语法锁定作为体相耦合断裂的结构性条件。"
                    "本文与帕森斯AGIL框架、结构功能主义、系统动力学进行对话，并在个人、组织、国家、文明四个尺度上展示体相耦合的经验可及性。",
        "note": "统一体相定义（体＝动力-规则协同的内在结构，不是动力层；动力层与规则层是它的两侧）；「特征层」全篇改为「相」，"
                "副标题同步由「动力层与特征层的生成耦合」改为「体与相的生成耦合」；理论层只有三态（三元特征的三型），删除五态表述；"
                "5.4 由「语法锁定的破局路径」改为「三种锁定各自的机制」；撤回「干预」一词；撤回对母本的全部引用；"
                "「语法锁定是结构判断」改为「结构状态」。",
    },
    {
        "key": "p8",
        "prev": "24688727",          # 第八篇 v2.0
        "label": "第八篇·分层异步",
        "title": "治水学论纲·第八篇：分层异步——动力-规则共生的核心机制",
        "files": ["DST-Outline-8-Layered-Asynchrony-v2.1.pdf",
                  "DST-Outline-8-Layered-Asynchrony-v2.1.docx"],
        "abstract": "本文提出并论证分层异步——动力-规则共生的核心机制。本文论证：无动力则系统僵化消亡，无规则则动力崩溃失控。"
                    "动力需要规则提供稳定预期和协作框架，规则需要动力突破旧规则、建立新规则。本文进一步论证：动力与规则的动态适配"
                    "不是静态均衡，而是持续的相互调整过程。这个过程永远无法完全闭合，因为三浪异步（时间维度的不同步）与分层异步"
                    "（结构维度的非同步耦合）共同构成了结构性条件。本文在分层异步条件下重新定义“三浪失配”——动力层与规则层之间"
                    "持续进行的、永远无法完全闭合的动态适配过程，其可观测形态是“响应缺口”。匹配是响应缺口未导致功能损害持续累积的状态，"
                    "不是失配的消除。失配才是系统的结构性常态。本文与系统动力学、复杂适应系统理论、结构功能主义进行对话，"
                    "并在个人、组织、国家、文明四个尺度上展示动力-规则共生的经验可及性。",
        "note": "修正 0.4「动力-规则-特征-共生」为「动力-规则-共生」（原表述与本篇三处声明冲突）；响应缺口判据统一为"
                "「超过承受窗口」（原 5.2 一处写作「响应周期与技术变化周期的比值超过临界阈值」）；理论层只有三态；"
                "撤回「干预」一词；撤回对母本的全部引用；「规则层由三种机制构成」改为「三种操作」；"
                "「语法锁定是结构判断」改为「结构状态」。",
    },
    {
        "key": "p9",
        "prev": "24702636",          # 第九篇 v2.0
        "label": "第九篇·语法锁定",
        "title": "治水学论纲·第九篇：语法锁定——失配在结构层的制度化沉淀",
        "files": ["DST-Outline-9-Syntax-Lock-v2.1.pdf",
                  "DST-Outline-9-Syntax-Lock-v2.1.docx"],
        "abstract": "本文提出并论证语法锁定——失配在结构层的制度化沉淀。本文论证：失配到锁定之间，不是时间量的延长，"
                    "而是两次质性跃迁——第一次是系统丧失动态调整能力（失配沉淀为锁定模式），第二次是这种状态在语法结构中制度化"
                    "（锁定模式沉淀为语法锁定）。语法锁定的本质是耦合停止工作：动力层已经变化，规则权重不再据此调整，"
                    "二者不再互为条件。判断共生是否断裂，看的不是权重的高低，是权重还动没动——动，则强也是共生；不动，则均也是断裂。"
                    "据此，语法锁定分为三种类型（疏浚锁定、方舟锁定、祭祀锁定），各断裂一条核心命题。本文进一步论证两项限定："
                    "其一，型只修饰特征、不修饰系统，锁定不是某一型特征的样子，是两个时点之间的关系，静态的权重分布判不出锁定；"
                    "其二，本概念在效力上是诊断类型，与病理学的分类相当，是经验性的、可修订的，不是真值判断。"
                    "本文并为语法锁定的判定规则提供理论根据与完整形态，给出可证伪条件与诊断边界。",
        "note": "新增 2.0 节「型只修饰特征，不修饰系统」——给系统定型是对过去应对方式的历史归纳，属刻板印象，与当下状态无关，"
                "且越过「只呈现、不判本质」的界线；重写 2.1 定义，给出三个必须同时成立的限定（失配已经变化／主导型未随之调整／"
                "滞后已使响应周期超过风险窗口）；重写 2.2 本质（共生断裂不是某一元强，是耦合停止工作）；"
                "新增 2.6 节「这个概念的效力：诊断类型，不是真值判断」；1.5 判据由「可修复性的丧失」改为「调整是否还能生效」"
                "（行为观察而非结果评价）。",
    },
]


def call(method, url, **kw):
    for attempt in range(3):
        r = requests.request(method, url, headers=kw.pop("headers", H_AUTH),
                             timeout=180, **kw)
        if r.status_code < 300:
            return r
        if attempt == 2:
            print("   !! HTTP", r.status_code, r.text[:300])
            r.raise_for_status()
        import time
        time.sleep(4)


def vt(v):
    try:
        return tuple(int(x) for x in str(v).replace("v", "").split("."))
    except Exception:
        return (0,)


def run(p):
    print("\n===", p["key"], p["label"], "-> v" + VER)
    prev = call("GET", f"{API}/{p['prev']}").json()
    cur = str(prev["metadata"].get("version", "")).strip()
    print("   旧记录:", prev.get("doi"), "| version:", cur or "(无)", "| files:", len(prev.get("files", [])))
    if cur and cur.startswith(VER):
        print("   已是目标版本，跳过")
        return {"key": p["key"], "skipped": True, "doi": prev.get("doi")}
    if cur and vt(cur) > vt(VER):
        print(f"   !! 当前 {cur} 高于目标 {VER}，跳过")
        return {"key": p["key"], "skipped": True, "doi": prev.get("doi"), "reason": "higher"}

    draft = call("POST", f"{API}/{p['prev']}/actions/newversion").json()
    did = draft["links"]["latest_draft"].rstrip("/").split("/")[-1]
    d = call("GET", f"{API}/{did}").json()
    print("   新 draft:", did, "| 继承文件:", len(d.get("files", [])))

    for f in d.get("files", []):
        call("DELETE", f"{API}/{did}/files/{f['id']}")

    bucket = d["links"]["bucket"]
    for name in p["files"]:
        data = open(os.path.join(HERE, name), "rb").read()
        call("PUT", f"{bucket}/{quote(name)}", headers=BIN, data=data)
        print(f"   ↑ {name} {len(data)} B")

    md = dict(d["metadata"])
    old_desc = md.get("description", "") or ""
    tag = f"v{VER} 修订（{PUBDATE}）"
    if tag not in old_desc:
        md["description"] = (old_desc.rstrip() + "\n\n---\n\n"
                             + f"**{tag}** 本版按 2026-12-01 定稿更新全文（含文件与摘要）。\n\n"
                             + "**本篇改动**：" + p["note"] + "\n\n"
                             + "**摘要（v2.1）**：" + p["abstract"])
    md["title"] = p["title"]
    md["version"] = VER
    md["publication_date"] = PUBDATE
    for k in ["dates", "relations", "prereserve_doi"]:
        md.pop(k, None)
    call("PUT", f"{API}/{did}", json={"metadata": md})

    rec = call("POST", f"{API}/{did}/actions/publish").json()
    print("   ✅ 已发布:", rec.get("doi"), "| concept:", rec.get("conceptdoi"))
    return {"key": p["key"], "doi": rec.get("doi"), "concept": rec.get("conceptdoi"),
            "version": VER, "files": len(p["files"]), "title": p["title"]}


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out = []
    for p in PAPERS:
        if only and p["key"] != only:
            continue
        out.append(run(p))
    print("\n=== 汇总 ===")
    for x in out:
        print("  ", x)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
