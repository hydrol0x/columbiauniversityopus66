# second round of 4K comparisons (renders with build/morningside)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$1; mkdir -p $O; F="timeout 150 python3 $S/film.py"
$F crop $O/conc492.jpg tour:492 2700 1500 1300
$F crop $O/uris508.jpg tour:508 1900 900 1400
$F crop $O/land260.jpg tour:260 1700 1750 1500
$F crop $O/schap572.jpg tour:572 400 900 1100
$F crop $O/but1670.jpg tour:1670 1900 1000 1400
