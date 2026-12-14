#!/usr/bin/env python3
"""codemap — a small, install-free code map for a browser-extension / web project (the idea of Graphify, kept tiny).

Why: an AI agent that reads one compact map first does not have to grep and open dozens of files to learn
where something lives — fewer tokens, fewer misses (e.g. a feature done for one platform but not the others).

What it writes (into --out, default ./CODEMAP.md, plus codemap.json):
  1. Files: every JS / HTML / PY file with its size and its top-level functions / exported names
  2. Messages: every chrome.runtime message type — which file HANDLES it (case 'X' / m.type === 'X') and which files SEND it
  3. Globals: self.__name / global.NAME objects and the file that defines them (what other files call)
  4. Platform parity: for each feature keyword, which platforms (amazon / ebay / shopify / walmart) mention it
  5. Alarms and storage keys (kv 'name') with their files
No LLM, no network, no dependencies: plain regexes over the files. Re-run after each change (seconds).

Usage:  python3 tools/codemap.py PATH_TO_PROJECT [--out CODEMAP.md] [--parity parity.txt]
"""
import argparse, json, os, re, sys
from collections import defaultdict

SKIP_DIRS = {'node_modules', '.git', '.next', '__pycache__', '.venv', 'test-results', 'dist', 'build', 'vendor', 'third_party'}
EXT = {'.js', '.mjs', '.html', '.py', '.gs', '.ts', '.tsx', '.jsx'}
PLATFORMS = ['amazon', 'ebay', 'shopify', 'walmart', 'aliexpress']
DEFAULT_FEATURES = ['order panel', 'auto order', 'tracking', 'message template', 'home stock', 'violation', 'guard', 'listing care',
                    'repricer', 'agents', 'sheet', 'business', 'delete', 'trash', 'instructions', 'workspace', 'telegram', 'finance', 'refund']

RE_FUNC = re.compile(r'^\s{0,4}(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(', re.M)
RE_CONSTFN = re.compile(r'^\s{0,4}const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>', re.M)
RE_PYDEF = re.compile(r'^(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(|^class\s+([A-Za-z_]\w*)', re.M)
RE_CASE = re.compile(r"case\s+'([A-Z][A-Z0-9_]{2,})'")
RE_TYPEEQ = re.compile(r"(?:m|msg|message)\.type\s*!?===?\s*'([A-Z][A-Z0-9_]{2,})'")
RE_MAPKEY = re.compile(r"\b([A-Z][A-Z0-9]*_[A-Z0-9_]{2,}):\s*(?:async\s*)?\(")   # handler maps: { LISTED_FIND: () => … }
RE_SEND = re.compile(r"type:\s*'([A-Z][A-Z0-9_]{2,})'")
RE_GLOBAL = re.compile(r"(?:self|global|window)\.(__[A-Za-z]\w*|[A-Z][A-Z0-9_]{3,})\s*=\s*")
RE_ALARM = re.compile(r"alarms\.create\(\s*'([^']+)'")
RE_KV = re.compile(r"kv(?:Get|Set)\(\s*'([A-Za-z][\w:]*)'")


def files_of(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith('.')]
        for f in fs:
            if os.path.splitext(f)[1] in EXT:
                yield os.path.join(d, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--out', default='CODEMAP.md')
    ap.add_argument('--parity', help='a text file: one feature keyword per line (default: a built-in list)')
    ap.add_argument('--max-funcs', type=int, default=25)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    feats = DEFAULT_FEATURES
    if a.parity and os.path.exists(a.parity):
        feats = [l.strip() for l in open(a.parity, encoding='utf-8') if l.strip() and not l.startswith('#')]

    info, handles, sends, globals_, alarms, kvs = {}, defaultdict(set), defaultdict(set), {}, defaultdict(set), defaultdict(set)
    parity = {f: defaultdict(set) for f in feats}
    for p in sorted(files_of(root)):
        rel = os.path.relpath(p, root)
        if '/tests/' in '/' + rel or rel.startswith('tests'):
            continue
        try:
            s = open(p, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        lines = s.count('\n') + 1
        if p.endswith('.py'):
            fn = [x[0] or x[1] for x in RE_PYDEF.findall(s)]
        else:
            fn = RE_FUNC.findall(s) + RE_CONSTFN.findall(s)
        seen = []
        for x in fn:
            if x not in seen:
                seen.append(x)
        head = ''
        m = re.match(r'\s*/\*\s*(.+?)(?:\*/|\n)', s) or re.match(r'\s*"""(.+?)(?:"""|\n)', s) or re.match(r'\s*<!--\s*(.+?)-->', s)
        if m:
            head = re.sub(r'\s+', ' ', m.group(1)).strip()[:140]
        info[rel] = {'lines': lines, 'funcs': seen, 'about': head}
        for t in set(RE_CASE.findall(s)) | set(RE_TYPEEQ.findall(s)) | set(RE_MAPKEY.findall(s)):
            handles[t].add(rel)
        for t in set(RE_SEND.findall(s)):
            sends[t].add(rel)
        for g in set(RE_GLOBAL.findall(s)):
            globals_.setdefault(g, rel)
        for al in set(RE_ALARM.findall(s)):
            alarms[al].add(rel)
        for k in set(RE_KV.findall(s)):
            kvs[k].add(rel)
        low = s.lower()
        for f in feats:
            if f.lower() in low:
                for pl in PLATFORMS:
                    if pl in low or pl in rel.lower():
                        parity[f][pl].add(rel)

    out = ['# CODEMAP', '', f'Project: `{os.path.basename(root)}` · {len(info)} files · made by tools/codemap.py — read this before grepping.', '']
    out += ['## Messages (handled in → sent from)', '', '| type | handled in | sent from |', '|---|---|---|']
    for t in sorted(set(handles) | set(sends)):
        h = ', '.join(sorted(handles.get(t, []))) or '⚠ nobody'
        sd = ', '.join(sorted(sends.get(t, []))[:6]) or '—'
        out.append(f'| `{t}` | {h} | {sd} |')
    out += ['', '## Shared objects (defined in)', '']
    out += [f'- `{g}` — {f}' for g, f in sorted(globals_.items())]
    out += ['', '## Platform parity (which platforms a feature reaches — a gap is worth a look)', '', '| feature | ' + ' | '.join(PLATFORMS) + ' |', '|---|' + '---|' * len(PLATFORMS)]
    for f in feats:
        row = [('✔ ' + str(len(parity[f][pl]))) if parity[f][pl] else '—' for pl in PLATFORMS]
        out.append(f'| {f} | ' + ' | '.join(row) + ' |')
    out += ['', '## Alarms', ''] + [f'- `{k}` — {", ".join(sorted(v))}' for k, v in sorted(alarms.items())]
    out += ['', '## Stored keys (kv)', ''] + [f'- `{k}` — {", ".join(sorted(v)[:5])}' for k, v in sorted(kvs.items())]
    out += ['', '## Files', '']
    for rel, x in sorted(info.items()):
        fs = x['funcs'][:a.max_funcs]
        more = f' … +{len(x["funcs"]) - a.max_funcs}' if len(x['funcs']) > a.max_funcs else ''
        out.append(f'- **{rel}** ({x["lines"]} lines){" — " + x["about"] if x["about"] else ""}' + (f'\n  `{", ".join(fs)}`{more}' if fs else ''))
    open(a.out, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    json.dump({'files': info, 'handles': {k: sorted(v) for k, v in handles.items()}, 'sends': {k: sorted(v) for k, v in sends.items()},
               'globals': globals_, 'alarms': {k: sorted(v) for k, v in alarms.items()}, 'kv': {k: sorted(v) for k, v in kvs.items()},
               'parity': {f: {pl: sorted(v) for pl, v in d.items()} for f, d in parity.items()}},
              open(os.path.splitext(a.out)[0] + '.json', 'w', encoding='utf-8'), indent=1)
    orphans = sorted(t for t in sends if t not in handles)
    print(f'✔ {a.out}: {len(info)} files · {len(handles)} message types handled' + (f' · ⚠ sent but handled nowhere: {", ".join(orphans[:10])}' if orphans else ''))


if __name__ == '__main__':
    sys.exit(main())
