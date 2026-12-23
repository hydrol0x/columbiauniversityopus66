#!/bin/bash
# ab.sh W H N NAME 'python code on s (gbuffer.frag text)' ...: quick timings with changed copies of the surface shader
T=$PWD; W=$1; H=$2; N=$3; shift 3
while [ $# -gt 0 ]; do
  D=/dev/shm/ab_$1; mkdir -p $D/shaders; ln -sfn $T/assets $D/assets; cp shaders/* $D/shaders/
  python3 -I -c "
import sys
p='$D/shaders/gbuffer.frag'; s=open(p).read(); o=s
def r(a,b):
    global s
    assert a in s,a; s=s.replace(a,b,1)
$2
assert s!=o or '$1'=='base'; open(p,'w').write(s)"
  echo "== $1"; export VGL_READBACK=none QUICK=$N; xvfb-run -a ./build/morningside --bench --assets $D --size $W $H 2>&1 | grep -E "^GPU ms|\| [0-9.]+ [0-9.]+$|error|undecl" | cut -c1-54; shift 2
done
