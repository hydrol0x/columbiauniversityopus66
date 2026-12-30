#!/usr/bin/env python3
# What units.cpp wrote down: programs in which two kinds of texture want one unit, samplers nobody set (unit 0) and units without a picture of the kind that is asked for.
import re, subprocess, sys, os, collections
d = sys.argv[1]; info = {}
def look(i):
    if i in info: return info[i]
    t = open(f'{d}/{i}.glsl', errors='replace').read().split('//==== next stage\n'); decl, uses, reach, tag = {}, set(), set(), ''
    for s in t:
        if not s.strip(): continue
        p = subprocess.run(['cpp', '-undef', '-P', '-w', '-'], input=re.sub(r'^\s*#\s*(version|extension).*$', '', s, flags=re.M), capture_output=True, text=True).stdout
        for m in re.finditer(r'uniform\s+(?:(?:highp|mediump|lowp)\s+)?([ui]?sampler\w+)\s+([^;]+);', p):
            for n in re.findall(r'(\w+)\s*(?:\[[^\]]*\])?\s*(?:,|$)', m[2]): decl[n] = m[1]
        body = re.sub(r'uniform\s+(?:(?:highp|mediump|lowp)\s+)?[ui]?sampler[^;]+;', '', p); fn = collections.defaultdict(str)
        # functions and what each names
        for m in re.finditer(r'\b(\w+)\s*\(([^()]*)\)\s*\{', body):
            if m[1] in ('if', 'for', 'while', 'switch'): continue
            k, n = m.end(), 1
            while k < len(body) and n: n += {'{': 1, '}': -1}.get(body[k], 0); k += 1
            fn[m[1]] += body[m.end():k]
        words = {f: set(re.findall(r'\w+', b)) for f, b in fn.items()}; uses |= {n for n in decl if re.search(r'\b%s\b' % n, body)}; go, seen = ['main'], set()
        while go:
            f = go.pop()
            if f in seen or f not in words: continue
            seen.add(f); reach |= words[f] & set(decl); go += [w for w in words[f] if w in fn]
    defs = re.findall(r'^#define (\w+(?: \w+)?)\s*$', t[-2] if len(t) > 1 else t[0], flags=re.M)[:14]; heads = re.findall(r'^// (.{0,90})', '\n'.join(t), flags=re.M)
    F = []
    for st in t:
        e = st.strip()[-160:]
        F += [f for f, c in files if e and c.endswith(e)][:1]
    heads = F or heads
    info[i] = decl, uses, reach, defs, heads; return info[i]
files = []
for f in sorted(os.listdir(sys.argv[2])) if len(sys.argv) > 2 and os.path.isdir(sys.argv[2]) else []: files.append((f, open(sys.argv[2] + '/' + f, errors='replace').read().strip()))
rows = collections.OrderedDict(); drawn = set(); errors = []
for l in open(d + '/draws.txt'):
    w = l.split()
    if w[0] == 'ERROR': errors.append(l.strip()); continue
    i = int(w[0]); drawn.add(i); decl, uses, reach, defs, heads = look(i); S = []
    for x in w[1:]:
        n, k, u, f = x.split(':')
        if n in decl: S.append((n, decl[n], int(u), f, 'live' if f[0] == 'L' else 'reached' if n in reach else 'named' if n in uses else 'declared'))
    for a in range(len(S)):
        for b in range(a):
            p, q = S[b], S[a]
            if p[2] == q[2] and p[1] != q[1]: rows.setdefault((i, 'SHARED', f'{p[0]} {p[1]} ({p[4]}{"" if "s" in p[3] else ", never set"}) + {q[0]} {q[1]} ({q[4]}{"" if "s" in q[3] else ", never set"}) on unit {p[2]}', 'declared' in (p[4], q[4])), 0)
    for n, k, u, f, c in S:
        if c != 'declared' and f[1] == '-': rows.setdefault((i, 'NEVER SET', f'{n} {k} ({c})', False), 0)
        if c == 'live' and f[2:] != 'b' and ('A' if '2DArray' in k else '3' if '3D' in k else 'C' if 'Cube' in k else '2') not in f[2:]: rows.setdefault((i, 'EMPTY', f'{n} {k} on unit {u}', False), 0)
    # I: whole numbers under a sampler of others or the other way round; S: a map of depths compared or not, against what the sampler asks
    for n, k, u, f, c in S:
        if f[2:] != 'b' and c == 'live':
            for q, t in (('I', 'whole numbers against its kind'), ('S', 'compared depths against its kind')):
                if q in f[2:]: rows.setdefault((i, 'WRONG', f'{n} {k} on unit {u}: {t}', False), 0)
last = None
for (i, what, s, weak) in rows:
    if weak and '-a' not in sys.argv: continue
    if i != last: print(f'\n#{i} {" ".join(info[i][3])} | {" / ".join(info[i][4][:2])}'); last = i
    print('  ', what, s)
al = {int(f[:-5]) for f in os.listdir(d) if f.endswith('.glsl')}; print(f'\n{len(al)} programs, {len(drawn)} drew; never drew: {sorted(al - drawn)}'); print('\n'.join(errors[:20]))
