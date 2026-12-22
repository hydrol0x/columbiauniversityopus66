# second round of 4K comparisons (renders with build/morningside)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$1; mkdir -p $O; F="timeout 150 python3 $S/film.py"
$F crop $O/conc492.jpg tour:492 2700 1500 1300
$F crop $O/conc492.jpg tour:492 2700 1500 1300
$F crop $O/conc476.jpg tour:476 2400 1100 1300
