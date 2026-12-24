#!/usr/bin/env python3
"""Refuses what WebGL refuses and desktop compilers let pass: a struct chosen by ?: (write if / else instead). And calls of our own functions with the wrong number of arguments, which merges leave behind and no build notices."""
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
sys.exit(bad)
