#!/bin/bash
# ed.sh [PATCH.py] : apply to the clean copy, put a dumping copy in place, build, dump the triangles
. /tmp/claude-0/s/948675706019/scratchpad/mudd/env.sh; [ -n "$1" ] && { python3 $1 $O/b_mudd.clean.cpp || exit 1; }
python3 - <<'P'
O='/tmp/claude-0/s/948675706019/scratchpad/mudd/'; s=open(O+'b_mudd.clean.cpp').read(); d=open(O+'dump.txt').read().encode().decode('unicode_escape') if '\\n");' not in open(O+'dump.txt').read() else open(O+'dump.txt').read()
a='void build(World& w) {'; assert s.count(a)==1; b='compsci(w); if (getenv("MUDDCOUNT"))'; assert s.count(b)==1
open('src/b_mudd.cpp','w').write(s.replace(a,d+a).replace(b,'compsci(w); if (getenv("MUDDDUMP")) dump(w, getenv("MUDDDUMP")); if (getenv("MUDDCOUNT"))'))
P
g++ -std=gnu++17 -fsyntax-only -Isrc -Ithird_party src/b_mudd.cpp 2>&1 | grep error; $SLOT ninja -C build 2>&1 | grep -E "error|FAILED"; MUDDDUMP=$O/tris.bin MUDDCOUNT=1 $SLOT ./build/morningside --walk $O/w1.txt 2>&1 | grep -E "tris|dumped"
