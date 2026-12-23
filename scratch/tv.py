import sys,time,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as f; v=f.v
if __name__=='__main__':
    P={int(k):w for k,w in json.load(open(S+'refvid/tour.poses.json')).items()}; e=v.Engine('/tmp/tv'); n=0
    for s in range(200,560,2):
        if s in P or not(s-2 in P or s+2 in P): continue
        a=s-2 if s-2 in P else s+2; t=time.time(); r=v.solve(e,f.pic('tour',s),P[a],k=v.K1,name='p',rounds=3,verbose=True); print(s,'from',a,'inl',r['inl'],'of',r['n'],'res',round(r['res'],1),'ok',r['ok'],'eye',round(float(r['cam'][2]-r.get('ground',0)),2),'t',round(time.time()-t,2),flush=True); n+=1
        if n>7: break
    e.close()
