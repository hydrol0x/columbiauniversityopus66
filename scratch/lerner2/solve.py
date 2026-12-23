"""solve.py FILM FROM TO : private cameras for frames round Lerner (build/morningside, video_match)"""
import sys,os,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc; v=fc.v
film,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); OUT=S+f'lerner2/x_{film}_{a}.json'
P={int(k):c for k,c in json.load(open(S+f'refvid/{film}.poses.json')).items()}; X=json.load(open(OUT)) if os.path.exists(OUT) else {}
fov=fc.lens(film)[0]; C={}
if film=='tour': C={int(k):[*c[:5],fov,c[5]] for k,c in json.load(open(S+'lerner2/cams.json')).items()}
eng=v.Engine('/tmp/ls_%s_%d'%(film,a)); todo=[s for s in range(a,b+1,2) if s not in P]; good={**P,**{int(k):c for k,c in X.items()}}
for rnd in range(3):
    left=[]
    for s in sorted(todo,key=lambda s:min(abs(s-k) for k in good)):
        if s in good: continue
        img=fc.flat(film,s)
        if img is None: continue
        near=sorted(good,key=lambda k:abs(k-s))[:4]; near=[k for k in near if abs(k-s)<=8]; links=[(fc.flat(film,k),good[k]) for k in near]
        st=C.get(s); st=st or (good[near[0]] if near else None)
        if st is None: left.append(s); continue
        pre=v.light(str(s)) if film=='tour' else 'overcast'
        try: r=fc.solve(eng,img,links,st,fov,False,4,pre)
        except Exception as e: print('err',s,repr(e)[:200],flush=True); eng.close(); eng=v.Engine('/tmp/ls_%s_%d'%(film,a)); r=None
        if r is None: left.append(s); print(s,'none',near,flush=True); continue
        print(s,r['ok'],r['fit'],[round(x,2) for x in r['cam']],near,flush=True)
        if r['ok'] or r['fit'][0]>=60 or r['fit'][3]>=250 and .7<r['fit'][4]<3: good[s]=r['cam']; X[str(s)]=r['cam']; json.dump(X,open(OUT,'w'))
        else: left.append(s)
    todo=left
eng.close(); print('left',todo)
