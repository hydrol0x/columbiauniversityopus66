# bash before.sh PREFIX : the same cut-outs each time
S=/tmp/claude-0/s/948675706019/scratchpad; P=$1; shift
while read n v u w W; do [ -n "$1" ] && ! echo " $* " | grep -q " $n " && continue; python3 $S/film.py crop $S/tables/${P}_$n.jpg $v $u $w $W || echo fail $n; done <<L
a600 tour:600 2150 1700 1300
b552 tour:552 2700 1500 1200
c648 tour:648 750 1700 1500
d1008 tour:1008 1100 1800 1600
e1080 tour:1080 1920 1500 1800
f1392 tour:1392 2050 1500 1400
g1536 tour:1534 1920 1500 2400
h1208 tour:1208 1000 1550 1400
i1912 tour:1912 1920 1500 1800
j1880 tour:1880 1920 1500 2000
k832 tour:832 1920 1400 2000
L
# renders with morningside through video_match (runs on the machine)
