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
# a call of a void function joined to something else by a comma: desktop compilers take it, WebGL refuses the whole program
void = {m[1] for s in code.values() for m in re.finditer(r'\bvoid\s+(\w+)\s*\([^()]*\)\s*\{', s)}
for f, s in code.items():
    for m in re.finditer(r'\b(\w+)\s*\(', s):
        if m[1] not in void or m.start() in heads[f]: continue
        d, e = 0, m.end() - 1
        while e < len(s):
            d += (s[e] == '(') - (s[e] == ')')
            if not d: break
            e += 1
        if s[e + 1:e + 40].lstrip()[:1] == ',' or s[:m.start()].rstrip()[-1:] == ',': print('%s:%d: %s gives nothing back and stands beside a comma, which WebGL refuses' % (os.path.basename(f), s.count('\n', 0, m.start()) + 1, m[1])); bad = 1
PAIR = {')': '(', ']': '[', '}': '{'}
for f, s in code.items():
    if not re.search(r'^\s*#\s*(?:else|elif)', s, re.M):      # with two versions of a line in one file the count may rightly differ
        st = []
        for i, c in enumerate(s):
            if c in '([{': st.append((c, i))
            elif c in PAIR:
                if not st or st[-1][0] != PAIR[c]: print('%s:%d: %s without its partner' % (os.path.basename(f), s.count('\n', 0, i) + 1, c)); bad = 1; st = []; break
                st.pop()
        if st: print('%s:%d: %s is never closed' % (os.path.basename(f), s.count('\n', 0, st[-1][1]) + 1, st[-1][0])); bad = 1
    else:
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
sys.exit(bad)
