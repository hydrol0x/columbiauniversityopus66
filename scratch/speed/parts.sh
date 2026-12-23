#!/bin/bash
# parts.sh BASE: what single parts of the surface shader cost
S=/tmp/claude-0/s/948675706019/scratchpad; B=$1
mk() { rm -rf /dev/shm/bin_$1; cp -a /dev/shm/bin_$B /dev/shm/bin_$1; ln -sf bin_$B build/bin_$1; python3 -I - /dev/shm/bin_$1/shaders/gbuffer.frag "$2" "$3" <<'P'
import sys
p,a,b=sys.argv[1:4]; s=open(p).read(); assert a in s,a; open(p,'w').write(s.replace(a,b,1))
P
}
mk nosilt "if (level && dist < 260. && creep(mat) == 0" "if (false && level && dist < 260. && creep(mat) == 0"
mk nofall "if (uLitterR.w > 0. && gN.z > .8" "if (false && uLitterR.w > 0. && gN.z > .8"
mk nopar "if (!cut && disp > 0." "if (false && !cut && disp > 0."
mk nowx "#if KIND == 0 && !defined(NOWEATHER)" "#if 0"
mk noedge "edgy = DMIN < 90 &&" "edgy = false && DMIN < 90 &&"
python3 $S/speed/dual.py 3200 1800 30 1 $B nosilt nofall nopar nowx noedge | cut -c1-140
