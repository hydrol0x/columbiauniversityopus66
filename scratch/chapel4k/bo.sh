S=/tmp/claude-0/s/948675706019/scratchpad; cd $S/chapel4k; D=$1; mkdir -p $D
while read n v u w W H b; do python3 cf.py crop $D/$n.jpg tour:$v $u $w $W $H > /dev/null 2>&1; done <<'Q'
a 896 160 1050 500 500
b 892 520 1200 400 500
c 892 830 1500 200 500
d 896 2700 900 160 500
e 896 1520 1050 160 300
f 866 1900 1100 500 500
Q
