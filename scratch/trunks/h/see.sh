H=$1; bash $H/go.sh $H eaC0 $H/ea.ppm 2.6 2>&1 | grep "lod\|rror"; $H/hole fuR0 $H/fu.ppm 1.6 | grep lod;  $H/hole jmaple0 $H/jm.ppm 1.2 | grep lod; python3 - <<'P'
import cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/trunks/'
cv2.imwrite(T+'sv/clay.jpg',np.vstack([cv2.imread(T+'h/%s.ppm'%k) for k in('ea','fu','jm')]))
P
