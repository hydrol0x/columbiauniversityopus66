#!/bin/bash
# The crowd from beginning to end.   usage: tools/person/make.sh WORK MAKEHUMAN_DATA MAKEHUMAN_ASSETS [NAME...]
# WORK holds pf/ (the player's finished clothes) and b/player.npz; b/NAME.npz (bodies) and fine/NAME/ (their parts) are made here. STEPS chooses: base skin hair clothes cast (all when not set).
# After a change of clothes alone: STEPS="clothes cast"; of heads: "base skin hair cast"; of hair: "hair cast".
W=$1 D=$2 A=$3; shift 3; T=$(dirname "$0"); ALL="ada mei ruth ines kofi jun walt theo dev"; NAMES=${*:-$ALL}; STEPS=${STEPS:-base skin hair clothes cast}; says() { python3 -c "import json;c=json.load(open('$T/cast.json'))['$1'];print(c['$2'])"; }
has() { [[ " $STEPS " == *" $1 "* ]]; }
one() {
  n=$1; F=$W/fine/$n; mkdir -p $F
  has base && python3 $T/base.py $D $W/b/$n.npz $T/cast.json $n > $F/base.txt
  has skin && blender -b -P $T/skin.py -- $W/b/$n.npz $A $F skin=$(says $n skin) tone=$(says $n tone) short01 short03 > $F/skin.txt 2>&1 && rm -f $F/hair*      # the two styles only tell where hair grows out of the skin
  has hair && python3 $T/grow.py $W/b/$n.npz $F $(says $n hair)
  has clothes && python3 $T/warp.py $W/b/player.npz $W/b/$n.npz $W/pf $F tee jeans hoodie puffer shoes topb_autumn bag_summer bag_autumn bag_winter cap > $F/warp.txt 2>&1
}
for n in $NAMES; do one $n & [ $(jobs -r | wc -l) -ge 2 ] && wait -n; done; wait
has cast && python3 $T/assemble_cast.py $W/b $W/fine $T/../../assets/person $ALL
