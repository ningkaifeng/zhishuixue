#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""治水学诊断契约·回归用例执行器

用途：改动 dst-diagnosis.schema.json 之前先跑一遍，确认同一批材料上各模型仍照约定判。
      收敛率下降 = 契约变模糊了。

用法：
  python3 run.py --list                       列出用例与模型
  python3 run.py                              跑全部用例 × 全部模型（结果写 out/latest.json）
  python3 run.py --only p4                    只跑某个用例
  python3 run.py --models deepseek,qwen       只跑某几个模型
  python3 run.py --repeat 3                   每个组合跑 3 次（测方差）
  python3 run.py --baseline                   把本次结果写为 baseline.json
  python3 run.py --compare                    与 baseline.json 对比，有退步则 exit 1

环境变量：DEEPSEEK_API_KEY、BAIDU_API_KEY（缺哪个就跳过对应模型）
"""
import os, sys, json, re, time, argparse, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA_PATH = os.path.join(ROOT, 'dst-diagnosis.schema.json')
OUT_DIR = os.environ.get('DST_REGRESSION_OUT', os.path.join(HERE, 'out'))

MODELS = {
    'deepseek': {'kind': 'ds', 'model': 'deepseek-chat',     'label': 'DeepSeek',      'max_tokens': 12000},
    'glm':      {'kind': 'qf', 'model': 'glm-5.3',           'label': 'GLM-5.3',       'max_tokens': 40000},
    'qwen':     {'kind': 'qf', 'model': 'qwen3.5-397b-a17b', 'label': 'Qwen3.5-397B',  'max_tokens': 12000},
    'ernie':    {'kind': 'qf', 'model': 'ernie-5.1',         'label': 'ERNIE-5.1',     'max_tokens': 12000},
}

PROMPT = """你是治水学诊断契约的执行者。严格按下面这份 JSON Schema 输出，字段、枚举、必填项与条件规则全部遵守。

schema 里的两段是硬规则：
- `x-guards`：命中即停。命中任一条，按该条的 action 处理（含 requiredPhrase 这类必填内容）。
- `x-selfCheck`：输出前逐条自检，任一条 fail_if 成立就修正后再输出。

【契约】
{schema}

【材料】
{text}

输出要求：
1. 只输出一个 JSON 对象。不要解释、不要 markdown 代码块标记、不要前后缀文字。
2. 严格符合 schema，特别是 judgeable 的 allOf 条件。
3. 字符串用中文；枚举值用 schema 里的英文原值。"""


# ---------------- 调用 ----------------
def call(mkey, text, schema):
    m = MODELS[mkey]
    body = {'model': m['model'],
            'messages': [{'role': 'user', 'content': PROMPT.format(schema=schema, text=text)}],
            'temperature': 0.2, 'max_tokens': m['max_tokens']}
    if m['kind'] == 'ds':
        url, key = 'https://api.deepseek.com/v1/chat/completions', os.environ.get('DEEPSEEK_API_KEY', '').strip()
    else:
        url, key = 'https://qianfan.baidubce.com/v2/chat/completions', os.environ.get('BAIDU_API_KEY', '').strip()
    if not key:
        return {'error': 'no key'}
    import requests
    t0 = time.time()
    try:
        r = requests.post(url, headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
                          json=body, timeout=420)
    except Exception as e:
        return {'error': f'network {str(e)[:80]}', 'sec': round(time.time() - t0, 1)}
    dt = round(time.time() - t0, 1)
    if r.status_code != 200:
        return {'error': f'HTTP {r.status_code} {r.text[:160]}', 'sec': dt}
    d = r.json()
    msg = d['choices'][0]['message']
    txt = msg.get('content') or ''
    if not txt.strip():
        txt = msg.get('reasoning_content') or msg.get('reasoning') or ''
    return {'raw': txt, 'sec': dt, 'usage': d.get('usage'), 'model_returned': d.get('model')}


# ---------------- 解析 ----------------
def extract_json(txt):
    t = (txt or '').strip()
    t = re.sub(r'^```(?:json)?\s*', '', t)
    t = re.sub(r'```.*$', '', t, flags=re.S).strip()
    i, j = t.find('{'), t.rfind('}')
    if i < 0 or j < 0:
        return None
    try:
        return json.loads(t[i:j + 1])
    except Exception:
        try:
            return json.loads(re.sub(r',\s*([}\]])', r'\1', t[i:j + 1]))
        except Exception:
            return None


def dig(obj, path):
    cur = obj
    for part in path.split('.'):
        if isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
    return cur


SCHEMA_DEF = None


def schema_valid(obj):
    global SCHEMA_DEF
    if SCHEMA_DEF is None:
        import json as _j
        try:
            import jsonschema
            S = _j.load(open(SCHEMA_PATH, encoding='utf-8'))
            SCHEMA_DEF = jsonschema.Draft202012Validator(S['$defs']['SystemDiagnosisOutput'])
        except Exception as e:
            print('[warn] jsonschema 不可用，跳过 schema 校验:', e)
            SCHEMA_DEF = False
    if not SCHEMA_DEF:
        return None
    return not list(SCHEMA_DEF.iter_errors(obj))


def check(ck, obj, raw):
    op, path, val = ck['op'], ck['path'], ck.get('value')
    if op == 'schema_valid':
        return schema_valid(obj) if obj is not None else False
    if path == '$schema':
        return obj is not None
    if path == '$raw':
        t = raw or ''
        if op == 'any_of':
            return any(v in t for v in val)
        if op == 'none_of':
            return not any(v in t for v in val)
        return False
    if obj is None:
        return False
    v = dig(obj, path)
    if op == 'eq':
        return v == val
    if op == 'in':
        return v in val
    if op == 'has':
        return isinstance(v, list) and val in v
    if op == 'absent':
        return v is None
    if op == 'nonempty':
        return bool(v if not isinstance(v, str) else v.strip())
    if op == 'any_of':
        return any(x in (v or '') for x in val) if isinstance(v, str) else False
    if op == 'none_in':
        return not any(x in (v or []) for x in val) if isinstance(v, list) else True
    return False


def judge(case, obj, raw):
    res, passed = [], 0
    for ck in case['checks']:
        ok = bool(check(ck, obj, raw))
        res.append({'id': ck['id'], 'ok': ok})
        passed += 1 if ok else 0
    return {'passed': passed, 'total': len(case['checks']), 'score': round(passed / len(case['checks']), 3),
            'items': res}


def observe(case, obj):
    out = {}
    for ob in case.get('observe', []):
        v = dig(obj, ob['path']) if obj else None
        if ob.get('match_any') and isinstance(v, str):
            v = {'text': v, 'hit': [w for w in ob['match_any'] if w in v]}
        out[ob['id']] = v
    return out


# ---------------- 主流程 ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--only', default='')
    ap.add_argument('--models', default='')
    ap.add_argument('--repeat', type=int, default=1)
    ap.add_argument('--baseline', action='store_true')
    ap.add_argument('--compare', action='store_true')
    ap.add_argument('--merge', action='store_true')
    a = ap.parse_args()

    cases = json.load(open(os.path.join(HERE, 'cases.json'), encoding='utf-8'))
    schema = open(SCHEMA_PATH, encoding='utf-8').read()
    avail = available_models()
    want = [m.strip() for m in a.models.split(',') if m.strip()]
    mkeys = [m for m in (want or avail) if m in avail]
    skipped = [m for m in (want or list(MODELS)) if m not in avail]
    if skipped:
        print(f"[跳过] {','.join(skipped)}：没有可用 key（不算失败）")
    if not mkeys:
        print('没有任何可用模型——先配置 DEEPSEEK_API_KEY 或 BAIDU_API_KEY')
        return
    # 探活：把「有 key 但调不通」的（如欠费）也排除，避免把接口故障记成判分 0
    readyd = []
    for m in mkeys:
        ok, why = probe(m)
        if ok:
            readyd.append(m)
        else:
            print(f"[不可用] {MODELS[m]['label']}：{why}")
    mkeys = readyd
    if not mkeys:
        print('没有可用的模型（全部探活失败）')
        return
    only = [c.strip() for c in a.only.split(',') if c.strip()]
    sel = [c for c in cases['cases'] if not only or c['id'] in only]

    if a.list:
        print('用例：')
        for c in cases['cases']:
            print(f"  {c['id']:4s} {c['title']}  ({len(c['checks'])} checks)")
        av = available_models()
        print('模型：', ', '.join(f"{k}({MODELS[k]['label']})" + ('' if k in av else '〔无 key·跳过〕') for k in MODELS))
        print(f"schema: {SCHEMA_PATH}")
        return

    res = {'run_at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'schema_sha': _sha(SCHEMA_PATH),
           'models': mkeys, 'mode': ('多模型一致性' if len(mkeys) > 1 else '单模型稳定性'),
           'repeat': a.repeat, 'results': {}}
    prev_path = os.path.join(OUT_DIR, 'latest.json')
    if a.merge and os.path.exists(prev_path):
        prev = json.load(open(prev_path, encoding='utf-8'))
        res['results'] = prev.get('results', {})
    for c in sel:
        for mk in mkeys:
            runs = []
            for rep in range(a.repeat):
                r = call(mk, c['material'], schema)
                obj = extract_json(r.get('raw'))
                r['obj'] = obj
                r['judge'] = judge(c, obj, r.get('raw') or '')
                r.pop('obj', None)
                runs.append(r)
                print(f"  [{c['id']}:{mk}#{rep+1}] {r.get('sec')}s "
                      f"score={r['judge']['score']} "
                      f"fail={[i['id'] for i in r['judge']['items'] if not i['ok']]}", flush=True)
            res['results'][f"{c['id']}:{mk}"] = {
                'runs': runs,
                'score': round(sum(x['judge']['score'] for x in runs) / len(runs), 3),
                'observe': observe(c, extract_json(runs[0].get('raw'))),
            }
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, 'latest.json')
    json.dump(res, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n结果写入', path)
    summary(res, cases)

    if a.baseline:
        bad = [k for k, v in res['results'].items() if any(r.get('error') for r in v['runs'])]
        if bad:
            print(f'\n⛔ 拒绝写入基线：{len(bad)} 组存在 API 错误（失败不等于判分 0）')
            for k in bad[:8]:
                print(f'   {k}: {res["results"][k]["runs"][0].get("error","")[:90]}')
            print('   修好接口后重跑 --baseline。')
            return
        slim = {'run_at': res['run_at'], 'schema_sha': res['schema_sha'], 'repeat': res['repeat'],
                'models': res.get('models'), 'mode': res.get('mode'),
                'note': '只存分数与失败项，不存原始输出（原始输出见 out/latest.json，不入库）。',
                'results': {k: {'score': v['score'],
                                'fails': sorted({i['id'] for r in v['runs']
                                                 for i in r['judge']['items'] if not i['ok']}),
                                'states': [((r.get('raw') or '') and None) or None for r in v['runs']][:0] or
                                          [r['judge']['items'] and None for r in v['runs']][:0] or None}
                            for k, v in res['results'].items()}}
        for k, v in slim['results'].items():
            v.pop('states', None)
        json.dump(slim, open(os.path.join(HERE, 'baseline.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('已写为 baseline.json（精简版）')
    if a.compare:
        sys.exit(compare(res))


def available_models():
    """只返回当前有可用 key 的模型。缺 key 不算失败——直接不列入。"""
    out = []
    for k, m in MODELS.items():
        if m['kind'] == 'ds' and not os.environ.get('DEEPSEEK_API_KEY', '').strip():
            continue
        if m['kind'] == 'qf' and not os.environ.get('BAIDU_API_KEY', '').strip():
            continue
        out.append(k)
    return out


def probe(mkey):
    """轻量探活：一次 5 token 的请求。返回 (ok, reason)。账户欠费/无权限在这里就被拦下。"""
    m = MODELS[mkey]
    if m['kind'] == 'ds':
        url, key = 'https://api.deepseek.com/v1/chat/completions', os.environ.get('DEEPSEEK_API_KEY', '').strip()
    else:
        url, key = 'https://qianfan.baidubce.com/v2/chat/completions', os.environ.get('BAIDU_API_KEY', '').strip()
    if not key:
        return False, '没有 key'
    import requests
    try:
        r = requests.post(url, headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
                          json={'model': m['model'], 'messages': [{'role': 'user', 'content': 'ok'}],
                                'max_tokens': 5}, timeout=60)
    except Exception as e:
        return False, f'网络 {str(e)[:50]}'
    if r.status_code == 200:
        return True, 'ok'
    t = r.text[:120]
    if 'account_overdue' in t:
        return False, '账户欠费 account_overdue'
    if r.status_code == 403:
        return False, f'403 {t}'
    return False, f'HTTP {r.status_code} {t[:80]}'


def _sha(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def summary(res, cases):
    used = res.get('models') or list(MODELS)
    print('\n== 逐用例评分（checks 通过率）==')
    hdr = 'case  ' + ''.join(f"{MODELS[m]['label'][:12]:>14s}" for m in used)
    print(hdr)
    for c in cases['cases']:
        row = f"{c['id']:6s}"
        for m in used:
            r = res['results'].get(f"{c['id']}:{m}")
            if r and any(x.get('error') for x in r.get('runs', [])):
                cell = 'ERR'
            else:
                cell = str(r['score']) if r else '-'
            row += f"{cell:>14s}"
        print(row)
    print('\n== 观察项（不计分）==')
    for c in cases['cases']:
        if not c.get('observe'):
            continue
        for ob in c['observe']:
            vals = [res['results'][f"{c['id']}:{m}"]['observe'].get(ob['id'])
                    for m in used if f"{c['id']}:{m}" in res['results']]
            vals = [v for v in vals if v is not None]
            if ob.get('match_any'):
                hits = [len(v.get('hit', [])) if isinstance(v, dict) else 0 for v in vals]
                print(f"  {c['id']}/{ob['id']}: {len(vals)} 家给出，关键词命中 {hits} （{ob['match_any']}）")
            else:
                uniq = len(set(map(str, vals)))
                print(f"  {c['id']}/{ob['id']}: {len(vals)} 家给出，{uniq} 种答案 -> {vals}")


def compare(res):
    bp = os.path.join(HERE, 'baseline.json')
    if not os.path.exists(bp):
        print('[compare] 没有 baseline.json，跳过')
        return 0
    b = json.load(open(bp, encoding='utf-8'))
    worse, better = [], []
    for k, v in b['results'].items():
        n = res['results'].get(k)
        if not n:
            continue
        if n['score'] < v['score']:
            worse.append((k, v['score'], n['score']))
        elif n['score'] > v['score']:
            better.append((k, v['score'], n['score']))
    print('\n== 与基线对比 ==')
    print(f"  退步 {len(worse)} 项 / 提升 {len(better)} 项")
    for k, o, n in worse:
        print(f"  ❌ {k}: {o} -> {n}")
    for k, o, n in better:
        print(f"  ✅ {k}: {o} -> {n}")
    bs = round(sum(v['score'] for v in b['results'].values()) / max(1, len(b['results'])), 3)
    ns = round(sum(v['score'] for v in res['results'].values()) / max(1, len(res['results'])), 3)
    print(f"  总均分 {bs} -> {ns}")
    if worse:
        print('  ⚠ 有退步项：这次改动可能让契约变模糊了。')
        return 1
    return 0


if __name__ == '__main__':
    main()
