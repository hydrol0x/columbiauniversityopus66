. /tmp/claude-0/s/948675706019/scratchpad/low/e.sh
g++ -std=c++17 -O1 -march=native -w -Isrc -Ithird_party $L/pv/tocc.cpp $L/pv/b_low.o $(ls build/CMakeFiles/morningside.dir/src/*.o | grep -v "main.cpp.o\|b_low.cpp.o") -lpthread -o $L/pv/tocc
OCCMAP=$L/occ3.ppm $L/pv/tocc 2>&1 | tail -3; echo exit ${PIPESTATUS[0]}
python3 - <<'P'
import cv2,numpy as np; L='/tmp/claude-0/s/948675706019/scratchpad/low/'
c=cv2.imread(L+'occ3.ppm')[600:680,430:510]; u,n=np.unique(c.reshape(-1,3),axis=0,return_counts=True); print(u,n); cv2.imwrite(L+'occ.jpg',cv2.resize(c,None,fx=6,fy=6,interpolation=cv2.INTER_NEAREST))
P
