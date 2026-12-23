# tm.sh WORK OUT: pictures, then times per pass
T=/tmp/claude-0/s/948675706019/scratchpad/trees; bash $T/lf.sh $2 $1 $T/lf2.txt; cd $1; for n in t1 t2 t3 k72 k2334; do grep "^$n " $T/lf2.txt > $T/lf/s1.txt; echo $n $(PASSTIME=1 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 1024 --shots $T/lf/s1.txt $T/lf/x --size 1920 1080 --frames 40 2>&1 | grep gbuffer | tail -1); done
