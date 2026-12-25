#!/bin/bash
# The clothes of the cast from the sewing to the file for the engine: tools/person/make.sh WORK [sew|cut|move|pack ...]      (all four in this order if none is named)
#   WORK/b/NAME.npz      the bodies (base.py), player.npz among them
#   WORK/pf, WORK/fine/NAME      parts of the player and of everybody else (tailor.py, shoe.py, extras.py, skin.py; warp.py)
# sew: drape the four cuts by Blender's cloth (about 25 minutes); cut: seams, ranges, pictures; move: onto the other bodies; pack: assets/person/cast.bin and assets/person/cast (a minute)
set -e; cd "$(dirname "$0")/../.."; W=$1; shift; WHO="ada mei ruth ines kofi jun walt"; T=tools/person; [ $# = 0 ] && set -- sew cut move pack
for step; do case $step in
sew) for c in boxy crew wide; do blender -b -P $T/garments.py -- $W/b/player.npz $W/cloth $c; done;;
cut) for c in boxy crew wide down; do blender -b -P $T/tailor.py -- $W/b/player.npz $W/cloth $W/pf $c; done;;      # down: the quilted jacket, out of the sweatshirt
move) for n in $WHO; do python3 $T/warp.py $W/b/player.npz $W/b/$n.npz $W/pf $W/fine/$n boxy crew wide down; done;;
pack) python3 $T/assemble_cast.py $W/b $W/fine assets/person $WHO;;
esac; done
