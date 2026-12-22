T=$1; W=$2; bash $T/chk.sh $T $W; rm -rf $T/lodsrc/src $T/lodsrc/shaders; cp -r $W/src $W/shaders $T/lodsrc/; cd $T/lodsrc
python3 - <<'P'
import re
p='src/render.cpp'; s=open(p).read(); a="if (d > maxD) continue;"; print('hook',s.count(a)); s=s.replace(a,'static const float lk = getenv("LODK") ? float(atof(getenv("LODK"))) : 1.f; '+a+' if (P.tree || P.foliage) d *= lk;',1); open(p,'w').write(s)
P
rm -rf assets build; cp -r $W/assets assets; bash $T/lodc.sh
sed 's/ clear / overcast /; s/^clear/win/' $T/lodc.txt > $T/lodw.txt; for k in 1 1.25; do LODK=$k xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 1024 --shots $T/lodw.txt $T/lb_$k --size 1280 720 --frames 16 2>&1 | grep -c instanced; done
