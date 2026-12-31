# -*- coding: utf-8 -*-
'''从 knowledge-pack.json 生成 llms-full.txt（全量纯文本版，供 Agent 一次读完）'''
import json, io, os

SRC = 'knowledge-pack.json'
OUT = 'llms-full.txt'

if not os.path.exists(SRC):
    print('[skip] knowledge-pack.json 不存在，跳过 llms-full.txt 生成')
    raise SystemExit(0)

d = json.load(open(SRC, encoding='utf-8'))
L = []
A = L.append

A('# 治水学 · 全量知识包（llms-full.txt）')
A('')
A('> **消歧**：本站所称「治水学」专指 **Dynamic Sustenance Theory (DST)** —— 宁凯峰创立的、面向复杂适应系统的存续分析元理论。'
  '它**不是**「水利科学 / hydraulic engineering / water conservancy」的别称；'
  '英文缩写 DST 与 Dynamic Systems Theory（动态系统理论）、Dynamic Sparse Training（动态稀疏训练）仅为字母巧合，是不同体系。')
A('')
A('> **本文件与 llms.txt 的关系**：llms.txt 是**索引**（告诉你去哪找），本文件是**全量**（一次读完即可用）。'
  '两者同源，本文件由 knowledge-pack.json 自动生成。')
A('')
A('**版本**：v1.0 ｜ **生成日期**：%s ｜ **许可**：CC BY 4.0 ｜ **官网**：https://zhishuixue.com/' % d.get('date', ''))
A('**引用**：%s' % d.get('citedAs', ''))
A('')
_th_n = len((d.get('part5_thoughts') or {}).get('items') or [])
_cc_n = len((d.get('part6_concepts') or {}).get('items') or [])
A('**内容规模**：判据全文 + 判例 %d 篇（其中 %d 篇含六要素全文）+ 思想显影 %d 篇（五段全文）+ 术语 %d 条 + 治水历 18 格 + 概念卡 %d 张' % (
    d['part2_cases']['count'],
    len([x for x in d['part2_cases']['items'] if 'elements_full' in x]),
    _th_n,
    d['part3_terms']['count'],
    _cc_n))
A('')
A('---')
A('')

# ---- 一、这是什么 ----
A('## 一、这是什么')
A('')
w = d['what_this_is']
A(w['knowledge_unit'])
A('')
A('**回答任何问题前的三问**：')
for i, q in enumerate(w['three_questions_first'], 1):
    A('%d. %s' % (i, q))
A('')
A('> %s' % w['note'])
A('')

# ---- 二、使用边界 ----
A('## 二、使用边界（Usage Boundary）')
A('')
ub = d['usage_boundary']
A(ub['note'])
A('')
for r in ub['rules']:
    A('- **%s**：%s' % (r['id'], r['rule']))
A('')

# ---- 三、判据 ----
c = d['part1_criteria']
A('## 三、结构显影判据（怎么判一份显影做得对不对）')
A('')
A(c['purpose'])
A('')
A('### 3.1 绑定关系（最重要的一条）〔criteria.binding〕')
A('')
A('> **%s**' % c['binding']['rule'])
A('')
A(c['binding']['why'])
A('')
A(c['binding']['statement'])
A('')
A('### 3.2 明确不提供（%d 条）〔criteria.not_provided〕' % len(c['not_provided']))
A('')
for x in c['not_provided']:
    A('- ' + x)
A('')
A('### 3.3 硬规则（%d 条）〔criteria.hard_rules〕' % len(c['hard_rules']))
A('')
for r in c['hard_rules']:
    A('- **%s %s**：%s' % (r['id'], r['rule'], r['detail']))
A('')

s0 = c['step0_boundary']
A('### 3.4 第零步·承压位置检验（先于一切）〔criteria.step0_boundary〕')
A('')
A('**追问**：')
for q in s0['question']:
    A('- ' + q)
A('')
A('**成立判据**：%s' % s0['criterion'])
A('')
A('**不成立意味着什么**：%s' % s0['fail_means'])
A('')
A('**确认方式**：%s' % s0['confirmation'])
A('')
A('**常见误判**：')
for x in s0['common_mistakes']:
    A('- ' + x)
A('')

A('### 3.5 六要素逐项判据〔criteria.elements〕')
A('')
for e in c['elements']:
    A('#### %d. %s' % (e['order'], e['name']))
    A('')
    A('**核心追问**：%s' % e['question'])
    A('')
    A('**成立判据**：%s' % e['criterion'])
    A('')
    A('**不成立意味着什么**：%s' % e['fail_means'])
    A('')
    if e.get('reverse_path'):
        A('**反推路径**：')
        for x in e['reverse_path']:
            A('- ' + x)
        A('')
    if e.get('reverse_questions'):
        A('**反推三问**：')
        for x in e['reverse_questions']:
            A('- ' + x)
        A('')
    if e.get('common_mistakes'):
        A('**常见误判**：')
        for x in e['common_mistakes']:
            A('- ' + x)
        A('')

tt = c['transfer_test']
A('### 3.6 %s〔criteria.transfer_test〕' % tt['name'])
A('')
A('**规则**：%s' % tt['rule'])
A('')
A('**第一步**：%s' % tt['stage1'])
A('')
A('**第二步**：%s' % tt['stage2'])
A('')
A('**不通过意味着什么**：%s' % tt['fail_means'])
A('')

inh = c['inheritability']
A('### 3.7 %s〔criteria.inheritability〕' % inh['name'])
A('')
A('**核心追问**：%s' % inh['question'])
A('')
for ch in inh['checks']:
    A('- **%s %s**：%s' % (ch['id'], ch['ask'], ch['detail']))
A('')
A('**三种结果**：')
for k, v in inh['outcomes'].items():
    A('- **%s**：%s' % (k, v))
A('')

A('### 3.8 四尺度操作差异〔criteria.scale_rules〕')
A('')
A('**总规则**：%s' % c['scale_rules']['rule'])
A('')
for k in ('个人', '组织', '国家', '文明'):
    if k in c['scale_rules']:
        A('- **%s**：%s' % (k, c['scale_rules'][k]))
A('')

A('### 3.9 诊断书输出格式〔criteria.output_schema〕')
A('')
A('**%s**' % c['output_schema']['name'])
A('')
for x in c['output_schema']['fields']:
    A('- ' + x)
A('')

A('### 3.10 质检清单（%d 条）〔criteria.quality_check〕' % len(c['quality_check']))
A('')
for i, x in enumerate(c['quality_check'], 1):
    A('%d. %s' % (i, x))
A('')

A('### 3.11 常见用歪形态（%d 种）〔criteria.common_failures〕' % len(c['common_failures']['list']))
A('')
A(c['common_failures']['note'])
A('')
for x in c['common_failures']['list']:
    A('- **%s %s**：%s' % (x['id'], x['name'], x['desc']))
A('')

A('### 3.12 使用顺序〔criteria.usage〕')
A('')
for x in c['usage']:
    A(x)
A('')

_fb = c.get('failure_boundaries') or {}
if _fb.get('criteria'):
    A('### 3.13 失效边界（这套语法何时失效，%d 条判据）〔criteria.failure_boundaries〕' % len(_fb['criteria']))
    A('')
    A(_fb.get('note', ''))
    A('')
    for _x in _fb['criteria']:
        A('#### %s · %s' % (_x.get('id', ''), _x.get('name', '')))
        A('')
        A('- **依据**：%s' % _x.get('basis', ''))
        A('- **观测什么**：%s' % '；'.join(_x.get('observe', [])))
        A('- **怎么判**：%s' % _x.get('judge', ''))
        A('- **落档**：%s' % _x.get('verdict', ''))
        A('- **最小示例**：%s' % _x.get('example', ''))
        A('')
    A('- **默认阈值**：观测周期＝个人按月经组织·企业按季、国家·文明按年；N（未回摆周期）＝3；F2 同类损害重复＝2 次；F3 触发样本＝3 例。默认值立即生效、不标「待核」，可由修订程序调整。')
    A('')

_cal = c.get('calibration') or {}
if _cal:
    A('### 3.14 校准说明（2026-11-19 起生效）〔criteria.calibration〕')
    A('')
    A('**定位**：' + _cal.get('positioning', ''))
    A('')
    A('**已撤回的说法**：')
    for _x in _cal.get('withdrawn', []):
        A('- ' + _x)
    A('')
    A('**阅读规则**：' + _cal.get('reading_rule', ''))
    A('')
    A('**不在取代范围**：' + _cal.get('not_covered', ''))
    A('')
    A('要点页：https://zhishuixue.com/calibration.md')
    A('')

# ---- 四、判例 ----
A('## 四、判例（%d 篇）' % d['part2_cases']['count'])
A('')
A(d['part2_cases']['note'])
A('')

for cs in d['part2_cases']['items']:
    A('### %s｜%s' % (cs['id'], cs['title']))
    A('')
    A('- **归目**：%s ｜ **场景**：%s' % (cs['category'], cs['scene']))
    A('- **治水学接口**：%s' % cs['interface'])
    A('- **杠杆落点**：%s' % cs['lever'])
    if cs.get('concepts'):
        cx = cs['concepts']
        names = [x['name'] if isinstance(x, dict) else x for x in cx]
        A('- **概念**：%s' % '、'.join(names))
    A('- **摘要**：%s' % cs['summary'])
    if cs.get('effect'):
        A('- **设局时的预判**：%s' % cs['effect'])
    if cs.get('reusable_condition'):
        A('- **适用条件**：%s' % cs['reusable_condition'])
    if cs.get('non_applicable'):
        A('- **不适用**：%s' % cs['non_applicable'])
    if cs.get('elements_full'):
        A('')
        A('**六要素全文**：')
        A('')
        for k in ('情境', '信号', '排除', '行动', '预期', '修正'):
            if k in cs['elements_full']:
                A('**%s**' % k)
                A('')
                A(cs['elements_full'][k])
                A('')
    if cs.get('source_note'):
        A('**信源**：%s' % cs['source_note'])
        A('')
    A('- **原文页**：%s' % cs['url'])
    A('')

# ---- 五、思想显影 ----
_th = d.get('part5_thoughts') or {}
if _th.get('items'):
    A('## 五、%s（%d 篇）' % (_th.get('name', '思想显影'), _th['count']))
    A('')
    A(_th.get('note', ''))
    A('')
    A('**使用边界**：')
    for x in _th.get('usage_boundary', []):
        A('- ' + x)
    A('')
    for t in _th['items']:
        A('### %s｜%s' % (t['num'], t['full_title']))
        A('')
        A('- **归目**：%s ｜ **命名**：%s' % (t.get('category', ''), t.get('naming', '')))
        A('- **显影限度**：%s' % t.get('limit_notice', ''))
        if t.get('dialogue'):
            A('')
            A('- **对话脚注**：%s' % t['dialogue'])
        A('')
        for sec in t.get('sections', []):
            A('#### %s' % sec['k'])
            A('')
            for para in [p for p in sec['v'].split('\n') if p.strip()]:
                A(para)
                A('')
        if t.get('vision'):
            A('#### 视野边界（这套显影看得见什么、看不见什么）')
            A('')
            for x in t['vision']:
                A('- ' + x)
            A('')
        if t.get('remainder'):
            A('#### 剩余物（这套语法没接住什么）')
            A('')
            for x in t['remainder']:
                A('- ' + x)
            A('')
        if t.get('anchors'):
            A('#### 厚度锚点（指向原典的路标）')
            A('')
            for an in t['anchors']:
                A('- %s%s' % (an.get('k', '') + ('：' if an.get('k') else ''), an['v']))
            A('')
        if t.get('faq'):
            A('#### 常见问法（%d 条）' % len(t['faq']))
            A('')
            for _q in t['faq']:
                A('**%s**' % _q['q'])
                A('')
                A(_q['a'])
                if _q.get('src'):
                    A('')
                    A('*依据：%s*' % _q['src'])
                A('')
        A('**结构档案**：边界＝%s ｜ 洪水＝%s ｜ 三种动能＝%s ｜ 三类规则操作＝%s ｜ 关键判断＝%s' % (
            t.get('border', ''), t.get('flood', ''), t.get('forces', ''),
            t.get('operations', ''), t.get('judgment', '')))
        A('')
        A('- 官网：%s' % t.get('url', ''))
        A('')

# ---- 六、术语 ----
A('## 六、术语本体（%d 条）' % d['part3_terms']['count'])
A('')
A(d['part3_terms']['note'])
A('')
if d['part3_terms'].get('count_note'):
    A('> %s' % d['part3_terms']['count_note'])
    A('')

cur_layer = None
for t in d['part3_terms']['items']:
    if t['layer'] != cur_layer:
        cur_layer = t['layer']
        A('### %s · %s' % (t['layer'], t['layerName']))
        A('')
    line = '- **%s**（%s）｜ %s ｜ %s' % (t['name'], t.get('en',''), t['id'], t['tier'])
    if t.get('broader'):
        line += ' ｜ 上位：%s' % t['broader']
    A(line)
    A('  %s' % t['definition'])
    if t.get('metaphor_of'):
        A('  > 隐喻名，正式术语为 %s；不得当作独立动能类型使用。' % t['metaphor_of'])
    if t.get('see_also'):
        A('  > 与 %s 是同一协同的两种视角。' % '／'.join(t['see_also']))
    if t.get('anchor'):
        A('  > %s' % t['anchor'])
A('')

# ---- 七、治水历 ----
cal = d['part4_calendar']
A('## 七、%s' % cal['name'])
A('')
A(cal['analogy'])
A('')
A('**%s**' % cal['steps'])
A('')
A('> %s' % cal['note'])
A('')
for cell in cal['cells']:
    A('### %s · %s' % (cell['id'], cell['term']))
    A('')
    A('- 俗称：%s' % cell.get('folk', ''))
    A('- 现象：%s' % cell.get('phenomena', ''))
    A('- 追问：%s' % cell.get('ask', ''))
    A('- 宜：%s' % cell.get('good', ''))
    A('- 忌：%s' % cell.get('avoid', ''))
    A('')

# ---- 九、结构概念集（SCS 概念卡）----
_p6 = d.get('part6_concepts') or {}
if _p6.get('items'):
    A('## 八、%s（%d 张）' % (_p6.get('name', '结构概念集（Structural Concept Set, SCS）'), _p6.get('count', len(_p6['items']))))
    A('')
    A(_p6.get('note', ''))
    A('')
    A('- 页面：%s' % _p6.get('url', ''))
    if _p6.get('urlEn'):
        A('- English page (cards in English only)：%s' % _p6.get('urlEn', ''))
    A('- 机器索引：%s' % _p6.get('index', ''))
    A('- DOI：%s' % _p6.get('doi', ''))
    A('- HF 数据集：%s' % _p6.get('hfDataset', ''))
    if _p6.get('githubDataset'):
        A('- GitHub 数据包（hf_scs/，同内容）：%s' % _p6.get('githubDataset'))
    if (_p6.get('githubRaw') or {}).get('cards'):
        A('  - cards raw：%s' % _p6['githubRaw']['cards'])
        A('  - long phrases raw：%s' % _p6['githubRaw'].get('longPhrases', ''))
    A('- 引用规则：%s' % _p6.get('citeRule', ''))
    A('')
    for c in _p6['items']:
        A('### %s · %s（%s）' % (c['id'], c['name_en'], c['name_zh']))
        A('')
        A('- **Definition (EN)**：%s' % c.get('definition_en', ''))
        A('- **定义**：%s' % c.get('definition_zh', ''))
        A('- **The cut**：%s' % c.get('cut_en', ''))
        A('- **判据三问**：' + ' ／ '.join(c.get('questions_zh', [])))
        A('- **误用**：' + ' ／ '.join(c.get('misuse_zh', [])))
        A('- **边界**：%s' % c.get('boundary_zh', ''))
        A('- **显影源**：%s ｜ 长语：%s' % (c.get('provenance_case', ''), c.get('long_phrase', '')))
        A('')
    A('---')
    A('')
# ---- 九、引用 ----
A('## 九、引用规范')
A('')
A(d['citation']['rule'])
A('')
A('- **知识包**：%s' % d['citation']['pack'])
A('- **判例**：%s' % d['citation']['case'])
if d['citation'].get('thought'):
    A('- **思想显影**：%s' % d['citation']['thought'])
A('- **单条术语**：%s' % d['citation']['term'])
A('- **理论母本**：%s' % d['citation']['master'])
A('')
A('---')
A('')

A('官方网站 / Official site：https://zhishuixue.com/ ｜ GitHub：https://github.com/ningkaifeng/zhishuixue')
A('作者：宁凯峰（Ning Kaifeng）｜ ORCID：https://orcid.org/0009-0001-4414-6058')

txt = '\n'.join(L)
io.open(OUT, 'w', encoding='utf-8').write(txt)
print('生成:', OUT)
print('字节:', len(txt.encode('utf-8')), '| 字符:', len(txt), '| 行数:', txt.count('\n') + 1)
