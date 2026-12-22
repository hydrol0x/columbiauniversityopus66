# 4K comparisons: jobK.sh OUTDIR [set]  (renders with build/morningside)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$1; mkdir -p $O; F="timeout 150 python3 $S/film.py"
if [ "$2" = b ]; then
:
$F crop $O/ham1396.jpg tour:1396 1183 1133 1000
$F crop $O/jj1504.jpg tour:1504 2700 1300 1200
$F flat $O/kent1244.jpg tour:1244 1300 1400 4 3
$F crop $O/phil976.jpg tour:976 2960 800 1100
$F crop $O/but1548.jpg tour:1548 1900 1000 1500
else

$F crop $O/low216.jpg tour:216 1700 1000 1300
$F flat $O/low334.jpg tour:334 900 900 3 2
$F crop $O/jour1888.jpg tour:1888 3350 1250 960
fi
