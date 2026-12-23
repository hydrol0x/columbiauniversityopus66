import sys,os,time,urllib.request
from find import D
R='/tmp/claude-0/s/948675706019/scratchpad/r4_sound/raw/'; n=0
for f in sys.argv[1:]:
    for l in open(f):
        c,*ids=l.split()
        for i in ids:
            if i not in D: print('not CC0/unknown',c,i); continue
            o=R+i+'.wav'
            if os.path.exists(o): continue
            u=f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{D[i]['set']}/{i}.wav"
            for t in range(3):
                try:
                    d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'dataset-fetch/1.0'}),timeout=60).read(); open(o,'wb').write(d); n+=len(d); break
                except Exception as e:
                    print(i,e); 
                    if '429' in str(e): sys.exit('rate limited')
                    time.sleep(3)
print(n/1e6,'MB')
