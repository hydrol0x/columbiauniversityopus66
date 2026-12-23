. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
mkdir -p $T/lod; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $T/lod.txt $T/lod --size 960 540 --frames 8 2>&1 | grep -c "instanced"
python3 - <<'P'
import cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/trees/lod/'
for p in ('overcast','clear'):
    for w in 'ab':
        B=np.stack([cv2.resize(cv2.imread(T+f'{p}_{w}{k:03d}.jpg',0),(32,18),interpolation=cv2.INTER_AREA).astype(np.float32) for k in range(120)]); D=np.abs(B[2:]-2*B[1:-1]+B[:-2]); m=D.mean((1,2)); x=np.percentile(D,99.5,axis=(1,2)); i=np.argsort(-m)[:6]
        print(p,w,'usual %.2f'%np.median(m),'largest',[(int(q)+1,round(float(m[q]),2),round(float(x[q]),1)) for q in i])
P
rm -rf $T/lodkeep; mkdir $T/lodkeep; cp $T/lod/*_b*.jpg $T/lod/*_a0[0-3]*.jpg $T/lodkeep; rm -r $T/lod
