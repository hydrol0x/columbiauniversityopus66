# fl.py VIEW...: save the full film picture locally
import sys,cv2,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
for q in sys.argv[1:]:
    f,s=F.view(q); o=f'{S}plants/r/film/{f}_{int(s):04d}.jpg'
    if not os.path.exists(o): cv2.imwrite(o,F.film(f,s),[1,94])
