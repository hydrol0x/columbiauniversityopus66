#!/usr/bin/env python3
"""Refuses what WebGL refuses and desktop compilers let pass: a struct chosen by ?: (write if / else instead)."""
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
sys.exit(bad)
