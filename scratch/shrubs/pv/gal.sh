# gal.sh OUT lod  : three rows of species seen from 4 m
S=/tmp/claude-0/s/948675706019/scratchpad; PV=$S/shrubs/pv; L=${2:-0}; D=${3:-5}
bash $PV/run.sh g1 1800 480 5.2 -$D 1.6 90 -9 30 $L <<X
yew 1.0 0 .48 .62
yew 2.5 0 .85 1.05
box 4.3 0 .45 .7
box 5.8 0 .75 1.0
block 8.0 0 1.0 1.0
yew 9.9 .6 .95 .9
X
bash $PV/run.sh g2 1800 480 5.2 -$D 1.6 90 -9 30 $L <<X
laurel .9 0 .65 .85
laurel 2.7 0 .95 1.25
rhodo 4.6 0 .75 .9
rhodo 6.7 0 1.15 1.35
juniper 9.2 0 1.2 .75
X
bash $PV/run.sh g3 1800 480 5.2 -$D 1.6 90 -9 30 $L <<X
canes .6 0 .42 1.1
open 2.0 0 .9 1.35
haze 3.7 0 .7 1.0
fall 5.2 0 .75 1.05 235 190 60
nandina 6.7 0 .6 1.05 200 90 80
strap 7.8 -.3 .5 .5
grass 8.9 0 .62 1.2
hydrangea 10.3 0 .7 1.05
cover 7.8 .8 .55 .17
cover 8.4 1.2 .55 .17
X
python3 -c "
import cv2,numpy as np; cv2.imwrite('$1',np.vstack([cv2.imread('$S/shrubs/g%d.jpg'%k) for k in (1,2,3)]))"
