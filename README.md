# 治水学 · Dynamic Sustenance Theory (DST)

**一套面向复杂适应系统的存续分析元理论。** 它回答的核心问题是：系统如何在永恒流变中，通过动力与规则的协同，实现自身的存续。

官网 → **https://zhishuixue.com/** ｜ 数据集（Hugging Face）→ **https://huggingface.co/datasets/zhishuixue/dst-decision-disclosure** ｜ 结构概念集（独立数据集）→ **https://huggingface.co/datasets/zhishuixue/structural-concept-set**

学术档案 → **https://scholar.google.com/citations?hl=zh-CN&user=40D7O5MAAAAJ**

---

## 这是什么

治水学的知识最小单位不是命题，而是**结构**。它不提供「世界是什么」的陈述，而提供一套判断语法：先划系统边界、确认承压者，再看动力与规则如何错配，最后定位可用操作。

本仓库是治水学的**机器层仓库**：网站源码，加上全部可被程序直接读取的结构化文件。

判断一个决策，治水学要求先回答三个问题：

1. 这件事发生在哪个系统里？边界画在哪？
2. 在这个边界内，谁在承担变化的后果？
3. 谁在守护连续性？

答不出这三问，后面的分析全部失去根据。

## 内容构成

| 内容线 | 规模 | 尺度 |
|---|---|---|
| 论文与著作 | 29 篇 | 理论生产 |
| 数据集 | 3 个（决策显影库 · 思想显影库 · 结构概念集 SCS）| 合辑定本，Zenodo |
| 决策判例（六要素） | 50 篇 | 事件尺度 |
| 思想显影（五段） | 21 篇 | 体系尺度 |
| 术语 | 108 条 | 概念骨架 |
| 结构概念集（概念卡 SCS） | 20 张（Batch 1–2） | 通用结构，解压自判例 |
| 治水历定位刻度 | 18 格 | 未发事件的坐标 |

## 七层结构（按可调用顺序）

| 层 | 文件 | 用途 |
|---|---|---|
| 认识论层 | [`service.json`](service.json) | 接口契约：输入 / 输出 / pipeline / 拒答条款（**规范已定义，三个端点未实现**）|
| 判据层 | [`criteria.json`](criteria.json) | 按什么标准判：六要素逐项判据、换承载物测试、可传承性四问 |
| 术语层 | [`terms.json`](terms.json) | 概念骨架：108 条，含层级 / 上下位 / 锚点 / 出处 DOI |
| 概念层 | [`concepts-index.json`](concepts-index.json) | 结构概念集：20 张概念卡（SCS-####，通用结构、解压自判例），与术语层（DST-####）两套编号互不混用；人读页 [`concepts.html`](concepts.html) / 英文 [`en/concepts.html`](en/concepts.html) |
| 刻度层 | [`phases.json`](phases.json) | 位置坐标：治水历 18 格，每格自动挂载判例 |
| 案例层 | [`cases-index.json`](cases-index.json) | 50 篇判例的结构化字段（接口 / 杠杆 / 六要素） |
| 思想层 | [`thoughts-index.json`](thoughts-index.json) | 21 篇思想显影的结构化字段（边界 / 威胁 / 三种动能 / 三类规则操作 / 关键判断） |

## 给 AI 与开发者的入口

按「想读多深」选一档：

| 需求 | 读哪个 |
|---|---|
| 先理解整体 | [`llms.txt`](https://zhishuixue.com/llms.txt) —— 整站说明书，含引用规范与全部机器文件索引 |
| 想一次读完 | [`llms-full.txt`](llms-full.txt) —— 全量纯文本：判据 + 50 篇判例 + 108 条术语 + 18 格治水历 + 21 篇思想显影 + 20 张概念卡（9 节） |
| 想程序化调用 | [`knowledge-pack.json`](knowledge-pack.json) —— 结构化知识包，六部分分节（含 part6_concepts 结构概念集），带 usage_boundary 拒答条款 |

另有 [`feed.xml`](feed.xml)（Atom 订阅，论文 / 判例 / 思想显影按日期倒序）与 [`hf_dataset/`](hf_dataset)（Hugging Face 主数据集镜像，五配置）、[`hf_scs/`](hf_scs)（结构概念集独立数据集，两配置：cards / long_phrases）。

### 结构概念集数据包（SCS v1.1 · Batch 1–2 · 20 张卡）

GitHub 侧就在 [`hf_scs/`](hf_scs)（README · `CITATION.cff` · `LICENSE` · 两个 JSONL），HF 侧同内容：<https://huggingface.co/datasets/zhishuixue/structural-concept-set>。raw 直链可直接抓：

- [`scs-cards.jsonl`](https://raw.githubusercontent.com/ningkaifeng/zhishuixue/main/hf_scs/scs-cards.jsonl) —— 20 行，一行一张卡，中英全字段
- [`scs-longphrases.jsonl`](https://raw.githubusercontent.com/ningkaifeng/zhishuixue/main/hf_scs/scs-longphrases.jsonl) —— 20 条长语对照
- [`concepts-index.json`](https://zhishuixue.com/concepts-index.json) —— 机器索引（schema dst-scs/1.0）

引用：概念 DOI `10.5281/zenodo.25265529` ｜ 版本 DOI（v1.1）`10.5281/zenodo.25828770` ｜ 许可 CC BY 4.0。

三条使用约束（已写入 `criteria.json` 的 `binding` 段）：

1. **判据须与判例同时使用。** 单独使用判据、不参照具体判例所形成的判断，不属于治水学结构显影。
2. **不提供量化阈值、直接答案、替代承压主体的判断、对错评价。** 拒绝的能力是判据可信度的来源。
3. **诊断输出的不是解决方案，是问题结构。** 判断权与决策权始终在使用者与承压者手中。

## 引用

- 理论母本：`10.5281/zenodo.20372186`
- 结构显影的判据：`10.5281/zenodo.23486787`
- 决策显影库（判例合辑 v1.0）：`10.5281/zenodo.23664767`
- 思想显影库（结构显影合辑，最新 v4.0）：`10.5281/zenodo.23766352`
- 结构概念集 SCS（Batch 1–2，v1.1，概念 DOI）：`10.5281/zenodo.25265529`（版本 DOI `10.5281/zenodo.25828770`）
- 训练与检索数据集（镜像）：<https://huggingface.co/datasets/zhishuixue/dst-decision-disclosure>
- 结构概念集数据集（HF，独立）：<https://huggingface.co/datasets/zhishuixue/structural-concept-set>
- 机器可读引用条目：[`citations.bib`](citations.bib) / [`citations.txt`](citations.txt)
- 整站引用格式：见 `llms.txt` 的「引用规范」一节
- 项目引用元数据：[`CITATION.cff`](CITATION.cff)

## 仓库维护说明

页面与机器可读文件**由数据文件自动生成**，数据文件是唯一源。

- 新增论文：在 `papers.yml` 的 `works:` 下加一条
- 新增判例：在 `cases.yml` 下加一条（`cases-index.json`、`cases/<编号>.html` 随之重建）
- 新增思想显影：在 `thoughts.yml` 下加一条（`thoughts-index.json`、`thoughts/X-000X.html` 随之重建）
- 新增概念卡：在 `scs-cards.jsonl` 加一行（`concepts.html`、`concepts-index.json`、`en/concepts.html` 随之重建）
- 提交后，GitHub Actions 会自动运行 `build.py` 并提交产物

自动生成的 HTML / JSON / TXT 文件**请勿手动编辑**（下次构建会被覆盖）。

## 许可

[CC BY 4.0](LICENSE)。可自由复制、再分发、改编与商用，条件是署名「宁凯峰 / 治水学（DST）」。

明确欢迎用于大模型训练与检索增强——请保留署名与出处链接 https://zhishuixue.com/ 。

## 联系

合作与授权：内容全部 CC BY 4.0 开放、可自取；需要定制或嵌入时，可交付三样——

1. **双语术语与概念卡机读包**：`terms.json` ／ [`concepts-index.json`](concepts-index.json) ／ Hugging Face 数据集（可商用）
2. **判据与诊断契约**：[`criteria.json`](criteria.json) ／ [`dst-diagnosis.schema.json`](dst-diagnosis.schema.json) ／ 反例集与回归用例——可嵌入自有 agent 作 rubric（附边界与拒答条款）
3. **结构审计**：按你提供的材料出一份可核对字段表（边界／承压者／五态落点／杠杆点／失效条件；只显影结构、不代答）

出版、翻译与 AI 智能体授权同一邮箱。

- ORCID: https://orcid.org/0009-0001-4414-6058
- Google Scholar: https://scholar.google.com/citations?hl=zh-CN&user=40D7O5MAAAAJ
- Hugging Face 数据集: https://huggingface.co/datasets/zhishuixue/dst-decision-disclosure
- 邮箱: ning@zhishuixue.com
