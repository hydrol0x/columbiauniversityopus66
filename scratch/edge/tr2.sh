S=/tmp/claude-0/s/948675706019/scratchpad; read n pr x y r < <(head -1 $S/edge/$1.txt); mkdir -p $S/edge/tr
MEASURE=2 TRUTH=${SPP:-96} TRUTHAT=$x,$y xvfb-run -a ./build/morningside --tex 1024 --shots $S/edge/$1.txt $S/edge/tr --size 960 540 --frames 24 2>&1 | grep -iE "error|bake:|tris|nlod"
rm -f $S/edge/tr/*.msr
