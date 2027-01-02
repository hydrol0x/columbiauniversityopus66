#!/usr/bin/env python3
"""Refuses what WebGL refuses and desktop compilers let pass: a struct chosen by ?: (write if / else instead). And calls of our own functions with the wrong number of arguments, which merges leave behind and no build notices; brackets that do not balance; IS(), ISM() and HAS() given more than one bare name.\nIt reads text only: a name that is missing altogether is found by the driver alone, so also look for "error" in the log of a run."""
import glob, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shaders'); src = {f: open(f).read() for f in sorted(glob.glob(R + '/*'))}; bad = 0
types = '|'.join(sorted({m for s in src.values() for m in re.findall(r'\bstruct\s+(\w+)', s)})); makers = '|'.join(sorted({m for s in src.values() for m in re.findall(r'\b(?:%s)\s+(\w+)\s*\(' % types, s)} | set(types.split('|'))))
def inner(t):      # drops everything in brackets: what a call is given may use ?: freely
    while True:
        n = re.sub(r'\([^()]*\)|\[[^][]*\]', '', t)
        if n == t: return n
        t = n
for f, s in src.items():
    for i, line in enumerate(s.split('\n'), 1):
        for part in line.split('//')[0].split(';'):
            p = inner(part)
            if '?' in p and (re.search(r'\b(?:%s)\s+\w+\s*=' % types, p) or re.search(r'[?:]\s*(?:%s)\b' % makers, p)): print('%s:%d: a struct chosen by ?:, which WebGL refuses: %s' % (os.path.basename(f), i, part.strip()[:140])); bad = 1
ids = set(re.findall(r'^ID\((\w+)', open(os.path.join(R, '..', 'src', 'shader_ids.inc')).read(), re.M))      # materials are asked for by the names of this list
for f, s in src.items():
    for i, line in enumerate(s.split('\n'), 1):
        for n in re.findall(r'\b(?:IS|HAS)\((\w+)\)', line.split('//')[0]):
            if n not in ids and n != 'X': print('%s:%d: no material is called %s in src/shader_ids.inc' % (os.path.basename(f), i, n)); bad = 1
# how many arguments each of our functions takes (any version of it, in any file), and what the calls give
def clean(t): return re.sub(r'//[^\n]*|/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m[0]), t, flags=re.S)
def given(t, i):      # number of arguments in the brackets that open at i
    d = 0; n = 0; any_ = False
    for c in t[i:]:
        if c in '([': d += 1
        elif c in ')]':
            d -= 1
            if not d: return n + any_
        elif c == ',' and d == 1: n += 1
        if d and not c.isspace() and not (c == '(' and d == 1): any_ = True
    return -1
code = {f: clean(s) for f, s in src.items()}; KIND = r'(?:void|bool|int|uint|float|[biu]?vec[234]|mat[234]|%s)' % (types or 'void'); takes = {}; heads = {f: set() for f in code}
for f, s in code.items():
    for m in re.finditer(r'\b' + KIND + r'\s+(\w+)\s*\(([^()]*)\)\s*\{', s):
        a = m[2].strip(); takes.setdefault(m[1], set()).add(0 if a in ('', 'void') else a.count(',') + 1); heads[f].add(m.start(1))
macros = {m for s in code.values() for m in re.findall(r'#define\s+(\w+)\(', s)}
for f, s in code.items():
    for m in re.finditer(r'\b(\w+)\s*\(', s):
        if m[1] in takes and m[1] not in macros and m[1] != 'main' and m.start() not in heads[f]:
            n = given(s, m.end() - 1)
            if n not in takes[m[1]]: print('%s:%d: %s takes %s arguments, not %d' % (os.path.basename(f), s.count('\n', 0, m.start()) + 1, m[1], ' or '.join(map(str, sorted(takes[m[1]]))), n)); bad = 1
nothing = {m[1] for s in code.values() for m in re.finditer(r'\bvoid\s+(\w+)\s*\(', s)}
for f, s in code.items():
    for i, l in enumerate(s.split('\n'), 1):
        for q in re.split(r'[;{}]', l):
            t = inner(q.strip())
            if re.match(r'(?:%s)\s*,' % '|'.join(sorted(nothing)), t) or re.search(r',\s*(?:%s)$' % '|'.join(sorted(nothing)), t) and not re.search(r'\b(?:void|const)\b', t) and '#' not in l: print('%s:%d: two calls joined by a comma, one of them without a result, which WebGL refuses: %s' % (os.path.basename(f), i, q.strip()[:120])); bad = 1
PAIR = {')': '(', ']': '[', '}': '{'}
for f, s in code.items():
    two = re.search(r'^\s*#\s*(?:else|elif)', s, re.M)
    for want in (0, 1) if two else (0,):      # of two versions of a part of the file once the first counts and once the last; the lines stay, so that the numbers fit
        keep, off = [], []
        for l in s.split('\n'):
            m = re.match(r'\s*#\s*(if|elif|else|endif)', l)
            if m and m[1] == 'endif' and off: off.pop()
            elif m and m[1].startswith('if'): off.append([len(keep), False])
            elif m and off:
                if want: keep[off[-1][0]:] = [''] * (len(keep) - off[-1][0])      # what came before goes
                else: off[-1][1] = True
            keep.append('' if m or any(o[1] for o in off) else l)
        st = []; first = '\n'.join(keep)
        for i, c in enumerate(first):
            if c in '([{': st.append((c, i))
            elif c in PAIR:
                if not st or st[-1][0] != PAIR[c]: print('%s:%d: %s without its partner' % (os.path.basename(f), first.count('\n', 0, i) + 1, c)); bad = 1; st = []; break
                st.pop()
        if st: print('%s:%d: %s is never closed' % (os.path.basename(f), first.count('\n', 0, st[-1][1]) + 1, st[-1][0])); bad = 1
    if two:
        for i, l in enumerate(s.split('\n'), 1):      # there at least the round ones of every statement on one line
            for q in re.split(r'[{}]', re.sub(r'\bfor\s*\([^{}]*', '', l)):
                if ';' in q and not l.lstrip().startswith('#') and q.count(')') > q.count('('): print('%s:%d: ) without its partner: %s' % (os.path.basename(f), i, q.strip()[:80])); bad = 1
    for m in re.finditer(r'\b(ISM?|HAS)\(([^()]*(?:\([^()]*\)[^()]*)*)\)?', s):
        if not s[s.rfind('\n', 0, m.start()) + 1:].lstrip().startswith('#') and not re.fullmatch(r'\s*\w+\s*', m[2]): print('%s:%d: %s takes one bare name: %s' % (os.path.basename(f), s.count('\n', 0, m.start()) + 1, m[1], m[0][:80])); bad = 1
# two files that meet in one program must not both own a global of the same name
def flat(t):      # the text outside all braces
    o = []; d = 0
    for c in t:
        if c == '}': d -= 1
        if d == 0: o.append(c)
        if c == '{': d += 1
    return ''.join(o)
own = {f: {m[1] for m in re.finditer(r'^[ \t]*(?:const\s+)?(?:bool|int|uint|float|[biu]?vec[234]|mat[234])\s+(\w+)\s*(?:=|;|\[)', flat(s), re.M)} for f, s in code.items()}
def joined(f, seen): seen.append(f); [joined(g, seen) for g in (os.path.join(R, m) for m in re.findall(r'^\s*#\s*include\s+"([^"]+)"', src[f], re.M)) if g in src and g not in seen]; return seen
for f in src:
    if f.endswith('.glsl'): continue
    at = {}
    for g in joined(f, []):
        for n in own[g]: at.setdefault(n, []).append(os.path.basename(g))
    for n, q in at.items():
        if len(q) > 1: print('%s: the global %s stands in %s' % (os.path.basename(f), n, ' and '.join(q))); bad = 1

# What a telephone may do in one program (the least that WebGL 2 promises, and many have no more): counted for every program that the engine builds, for each kind of device (TIER, src/quality.h)
import shutil, subprocess
LEAST = {'textures': 16, 'vectors from corners to pixels': 15, 'vectors of numbers for the pixels': 224, 'vectors of numbers for the corners': 256, 'values of a corner': 16, 'targets': 4, 'bytes in a block': 16384}
SRC = os.path.join(R, '..', 'src'); progs = {}
for f in sorted(glob.glob(SRC + '/*.cpp')):
    for m in re.finditer(r'\bbuild\("([^"]+)", *"([^"]+)"(?:, *("(?:[^"\\]|\\.)*") *\))?', open(f).read()): progs.setdefault((m[1], m[2]), set()).add((m[3] or '""')[1:-1].replace('\\n', '\n'))
S = '#define SURFACE\n'; I = '#define INST\n'; K = '#define KIND %d\n'
progs[('gbuffer.vert', 'gbuffer.frag')] = {S + I + '#define DMIN 0\n' + K % k for k in range(4)} | {S + K % 0 + '#define DMIN %d\n' % d for d in (0, 45, 90)}; progs[('gbuffer.vert', 'sprig.frag')] = {S + I + '#define SPRIG\n' + K % 2}
progs[('gbuffer.vert', 'shadow.frag')] = {'#define SHADOW\n' + K % 0} | {'#define SHADOW\n' + I + K % k for k in range(4)}; progs[('gbuffer.vert', 'shadow.frag')] |= {'#define PRESS\n' + d for d in progs[('gbuffer.vert', 'shadow.frag')]}; progs[('chapel.vert', 'chapel.frag')] = {S, S + '#define SEAT\n', S + '#define DOORS\n'}
cpp = next(([c] + a for c, a in (('cc', []), ('clang', []), ('gcc', []), ('emcc', [])) if shutil.which(c)), None); SIZE = {'mat4': 4, 'mat3': 3}
def full(f, depth=0): return re.sub(r'^\s*#\s*include\s+"([^"]+)"[^\n]*', lambda m: full(m[1], depth + 1), src[os.path.join(R, f)], flags=re.M) if depth < 5 else ''
def plain(t):      # after the preprocessor
    names = 'const int ' + ','.join('%s=0' % n for n in sorted(ids)) + ';\n'; t = names + full('frame.glsl') + t; t = re.sub(r'//[^\n]*', '', t); return t
def lists(t, kind):      # declared so: (type, name, how many)
    o = []
    for m in re.finditer(r'(?:^|[;{}\n])\s*(?:layout\s*\([^)]*\)\s*)?(?:flat\s+)?' + kind + r'\s+(?:(?:highp|mediump|lowp)\s+)?(\w+)\s+([^;{}()]+)(?=;)', t):
        for d in m[2].split(','): q = re.match(r'\s*(\w+)\s*(?:\[([^]]+)\])?', d); o.append((m[1], q[1], eval(q[2], {}) if q[2] else 1))
    return o
def used(t, l): return [d for d in l if len(re.findall(r'\b%s\b' % d[1], t)) > 1]
most = {}
if cpp:
    for (vs, fs), defs in sorted(progs.items()):
        for d in sorted(defs):
            for tier in range(3):
                T = []
                for f in (vs, fs): T.append(subprocess.run(cpp + ['-E', '-P', '-undef', '-w', '-x', 'c', '-'], input='#define WEB 1\n#define TIER %d\n#define SMN 2048.\n#define LOOK_SHADE 1\n#define LOOK_EYE 1\n#define LOOK_PEOPLE 1\n' % tier + ('#define HAND\n' if tier < 1 else '') + ('#define NOISEMAP\n' if tier < 2 and f in ('gbuffer.frag', 'sprig.frag') else '') + ('#define INSTMAP\n#define MULTI\n' if f == 'gbuffer.vert' and 'INST' in d and 'SPRIG' not in d else '') + d + plain(full(f)), capture_output=True, text=True).stdout)
                v, p = T; uv, up = used(v, lists(v, 'uniform')), used(p, lists(p, 'uniform')); block = re.search(r'uniform Frame \{([^}]*)\}', v); n = {}
                n['textures'] = len({u[1] for u in uv + up if 'sampler' in u[0]}); n['vectors from corners to pixels'] = sum(SIZE.get(x[0], 1) * x[2] for x in used(p, lists(p, 'in'))); n['values of a corner'] = sum(SIZE.get(x[0], 1) * x[2] for x in lists(v, 'in'))
                n['vectors of numbers for the pixels'] = sum(SIZE.get(x[0], 1) * x[2] for x in up if 'sampler' not in x[0]); n['vectors of numbers for the corners'] = sum(SIZE.get(x[0], 1) * x[2] for x in uv if 'sampler' not in x[0]); n['targets'] = len(lists(p, 'out'))
                n['bytes in a block'] = 16 * sum(SIZE.get(m[1], 1) * (int(q[2]) if q[2] else 1) for m in re.finditer(r'(\w+)\s+([^;]+);', block[1]) for q in re.finditer(r'(\w+)(?:\[(\d+)\])?', m[2])) if block else 0
                who = '%s + %s%s, tier %d' % (vs, fs, ' (' + ' '.join(d.replace('#define', '').split()) + ')' if d else '', tier)
                for k, x in n.items():
                    if x > most.get(k, (0, ''))[0]: most[k] = (x, who)
                    if x > LEAST[k]: print('%s: %d %s, but a telephone may have only %d' % (who, x, k, LEAST[k])); bad = 1
    if '-v' in sys.argv:
        for k, (x, who) in most.items(): print('%4d of %5d %s: %s' % (x, LEAST[k], k, who))# two calls that return nothing joined by a comma: a graphics card takes it, a browser does not
none = {m[1] for s in src.values() for m in re.finditer(r'\bvoid\s+(\w+)\s*\(', s)}
for f, s in src.items():
    for n, l in enumerate(s.split('\n'), 1):
        for m in re.finditer(r'\),\s*(\w+)\(', l):
            if m[1] in none: print('%s:%d: %s() returns nothing and stands after a comma' % (os.path.basename(f), n, m[1])); bad = 1
# y and z read past x: gcc does what is meant, the browser's compiler reads something else (src/core.h)
for f in glob.glob(os.path.join(R, '..', 'src', '*')):
    for n, l in enumerate(open(f, errors='replace').read().split('\n'), 1):
        if re.search(r'\(\s*&[^()]*(?:\.|->)x\s*\)\s*\[|\bfloat\s*\*\s*(?:const\s+)?\w+\s*=\s*&[\w.>\[\]-]+(?:\.|->)x\s*[;,+]', l.split('//')[0]): print('src/%s:%d: y and z are read past x: write v[c]' % (os.path.basename(f), n)); bad = 1
sys.exit(bad)
