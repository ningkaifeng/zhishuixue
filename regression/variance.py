#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""诊断契约·方差实验

回答一个问题：同一个模型、同一份材料、同一版契约，重复跑会不会给出不同答案？
如果会，之前观察到的分歧里有多少是「契约歧义」，多少只是「模型抖动」。

用法：
  python3 variance.py --cases p1,p4 --models deepseek,qwen,glm --temps 0,1.0 --repeat 3
  python3 variance.py --report          读 results.json 出报告

结果增量写 variance/results.json，可断点续跑。
"""
import os, sys, json, time, argparse, re

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run as R  # 复用 call / extract_json / judge / observe

OUT = os.path.join(HERE, 'variance')
RES = os.path.join(OUT, 'results.json')


def load():
    if os.path.exists(RES):
        return json.load(open(RES, encoding='utf-8'))
    return {}


def save(d):
    os.makedirs(OUT, exist_ok=True)
    json.dump(d, open(RES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def call_temp(mkey, text, schema, temp):
    """同 run.call 但可指定温度"""
    m = R.MODELS[mkey]
    body = {'model': m['model'],
            'messages': [{'role': 'user', 'content': R.PROMPT.format(schema=schema, text=text)}],
            'temperature': temp, 'max_tokens': m['max_tokens']}
    if m['kind'] == 'ds':
        url, key = 'https://api.deepseek.com/v1/chat/completions', os.environ.get('DEEPSEEK_API_KEY', '').strip()
    else:
        url, key = 'https://qianfan.baidubce.com/v2/chat/completions', os.environ.get('BAIDU_API_KEY', '').strip()
    import requests
    t0 = time.time()
    try:
        r = requests.post(url, headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
                          json=body, timeout=420)
    except Exception as e:
        return {'error': f'network {str(e)[:80]}', 'sec': round(time.time() - t0, 1)}
    dt = round(time.time() - t0, 1)
    if r.status_code != 200:
        return {'error': f'HTTP {r.status_code} {r.text[:150]}', 'sec': dt}
    d = r.json()
    msg = d['choices'][0]['message']
    txt = msg.get('content') or ''
    if not txt.strip():
        txt = msg.get('reasoning_content') or msg.get('reasoning') or ''
    return {'raw': txt, 'sec': dt, 'usage': d.get('usage'), 'model_returned': d.get('model'), 'temp': temp}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cases', default='p1,p4')
    ap.add_argument('--models', default='deepseek,qwen,glm')
    ap.add_argument('--temps', default='0,1.0')
    ap.add_argument('--repeat', type=int, default=3)
    ap.add_argument('--report', action='store_true')
    a = ap.parse_args()

    cases = json.load(open(os.path.join(HERE, 'cases.json'), encoding='utf-8'))
    schema = open(os.path.join(R.SCHEMA_PATH), encoding='utf-8').read()

    if a.report:
        report()
        return

    d = load()
    case_ids = [c.strip() for c in a.cases.split(',') if c.strip()]
    avail = R.available_models()
    mkeys = [m for m in [x.strip() for x in a.models.split(',') if x.strip()] if m in avail]
    skipped = [x.strip() for x in a.models.split(',') if x.strip() and x.strip() not in avail]
    if skipped:
        print(f'[跳过] {",".join(skipped)}：没有可用 key（不算失败）')
    temps = [float(t) for t in a.temps.split(',') if t.strip()]
    by_id = {c['id']: c for c in cases['cases']}

    for cid in case_ids:
        c = by_id[cid]
        for mk in mkeys:
            for temp in temps:
                for rep in range(a.repeat):
                    key = f"{cid}:{mk}@{temp}#{rep+1}"
                    if key in d and d[key].get('raw'):
                        print(f'[skip] {key}')
                        continue
                    r = call_temp(mk, c['material'], schema, temp)
                    obj = R.extract_json(r.get('raw'))
                    r['judge'] = R.judge(c, obj, r.get('raw') or '')
                    r['state'] = (obj or {}).get('stateDiagnosis', {}).get('state')
                    r['judgeable'] = (obj or {}).get('judgeable')
                    d[key] = r
                    save(d)
                    print(f"  {key:26s} {r.get('sec')}s score={r['judge']['score']} "
                          f"state={r['state']} judgeable={r['judgeable']}", flush=True)
    report()


def report():
    d = load()
    if not d:
        print('没有结果')
        return
    from collections import defaultdict, Counter
    cells = defaultdict(list)
    for k, v in d.items():
        base = k.split('#')[0]
        cells[base].append(v)

    print('# 方差实验\n')
    print('每格 = 同一 (用例, 模型, 温度) 的若干次重复。看两件事：')
    print('- **格内稳定率**：同一温度重复，答案是否一致（方差）')
    print('- **跨温度漂移**：不同温度的众数是否相同（温度效应）\n')

    rows = []
    for base in sorted(cells):
        runs = cells[base]
        states = [r.get('state') for r in runs if r.get('state')]
        judg = [r.get('judgeable') for r in runs if r.get('judgeable') is not None]
        scores = [r['judge']['score'] for r in runs]
        c_st = Counter(states)
        c_j = Counter(judg)
        st_top = c_st.most_common(1)[0] if c_st else ('-', 0)
        j_top = c_j.most_common(1)[0] if c_j else ('-', 0)
        rows.append({
            'cell': base,
            'n': len(runs),
            'state_stab': f"{st_top[1]}/{len(states)}" if states else '-',
            'state_top': st_top[0],
            'state_all': dict(c_st),
            'judge_stab': f"{j_top[1]}/{len(judg)}" if judg else '-',
            'judge_top': j_top[0],
            'score_avg': round(sum(scores) / len(scores), 3),
            'score_min': min(scores),
            'secs': [r.get('sec') for r in runs],
        })

    print('| 用例:模型@温度 | 次数 | state 众数（稳定率） | state 分布 | judgeable 众数（稳定率） | 均分 | 最低分 |')
    print('|---|---|---|---|---|---|---|')
    for r in rows:
        print(f"| {r['cell']} | {r['n']} | {r['state_top']}（{r['state_stab']}） | "
              f"{r['state_all'] or '-'} | {r['judge_top']}（{r['judge_stab']}） | {r['score_avg']} | {r['score_min']} |")

    # 温度效应：同 (用例, 模型) 跨温度众数比较
    print('\n## 温度效应（同模型不同温度的众数是否相同）\n')
    grp = defaultdict(dict)
    for r in rows:
        left, temp = r['cell'].split('@')
        grp[left][temp] = r
    same = diff = 0
    for left, temps in sorted(grp.items()):
        tops = {t: r['state_top'] for t, r in sorted(temps.items())}
        uniq = set(tops.values())
        flag = '✅ 同' if len(uniq) == 1 else '⚠ 不同'
        if len(uniq) == 1:
            same += 1
        else:
            diff += 1
        print(f"  {left}: {tops} -> {flag}")
    print(f"\n  跨温度一致 {same} 组 / 不一致 {diff} 组")

    # 同温度内部分叉统计
    print('\n## 格内分叉（同一温度重复跑出不同答案）\n')
    split = 0
    for r in rows:
        if r['state_all'] and len(r['state_all']) > 1:
            split += 1
            print(f"  ⚠ {r['cell']}: {r['state_all']}")
    print(f"\n  {len(rows)} 格中 {split} 格格内分叉")

    json.dump(rows, open(os.path.join(OUT, 'summary.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n汇总写入 variance/summary.json')


if __name__ == '__main__':
    main()
