S=/tmp/claude-0/s/948675706019/scratchpad
$S/speed/keep.sh f || exit 1; date -u
$S/edge/es.sh; echo es done
xvfb-run -a ./build/morningside --walk tests/walks.txt 2>&1 | grep -v " ok " | tail -4; date -u
grep -E "01_plaza|05_butler|07_stpauls|18_walksummer|24_evewalk|22_airsummer" $S/speed/views.txt > /dev/shm/v6.txt; export VIEWS=/dev/shm/v6.txt; $S/speed/binshots.sh f f
python3 -I - $S/speed/out/final.jpg <<'P'
import sys,glob
from PIL import Image
f=sorted(glob.glob('/dev/shm/sp_f/*.png')); im=Image.new('RGB',(1920,1080))
for i,p in enumerate(f[:6]): im.paste(Image.open(p).convert('RGB').resize((640,360)).resize((640,360)),(640*(i%3),360*(i//3)))
im=im.crop((0,0,1920,720)); im.save(sys.argv[1],quality=90)
P
