# final.sh TREE NAME : close-ups, walking frames, 4K views and rectified ground of one tree   (morningside)
X=/tmp/claude-0/s/948675706019/scratchpad/texpaving; mkdir -p $X/fin/$2 $X/fin/$2/cl $X/fin/$2/mv; cd $1
bash $X/cl.sh $1 $X/fin/$2/cl; bash $X/mv.sh $1 $X/fin/$2/mv; python3 $X/py/m4.py $X/fin/$2/m 190 236 312 328 378 400 744 980 998 1100 1138 1184 1306 1362 1610 1696 1874; python3 $X/py/gf.py $X/fin/$2/g $X/gff.txt; python3 $X/py/jt.py $X/fin/$2/j $X/jt.txt 2>&1 | grep -v "Warn\|  L=" | tail -13
