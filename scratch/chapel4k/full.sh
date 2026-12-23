# full.sh OUTDIR VIEW...: film | ours at 4K in one picture (7680 x 2160), repeated once when the picture is noise
S=/tmp/claude-0/s/948675706019/scratchpad; D=$1; shift; mkdir -p $D
for v in "$@"; do for k in 1 2 3; do $S/slot python3 $S/chapel4k/cf.py crop $D/${v//:/_}.jpg $v 1920 1080 3840 2160 > $D/log 2>&1; python3 - $D/${v//:/_}.jpg <<'P' && break
import cv2,sys; i=cv2.imread(sys.argv[1]); h=i[i.shape[0]//2:]; g=cv2.cvtColor(h,cv2.COLOR_BGR2GRAY).astype('f4'); s=(g-cv2.blur(g,(3,3))).std(); print(sys.argv[1],i.shape,'noise %.0f'%s); sys.exit(int(s>40))
P
done; done
