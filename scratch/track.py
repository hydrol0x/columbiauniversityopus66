import sys,os,pickle,time; os.environ['ELOFTR']='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
# track.py OUT start end step fov k x y yaw [pitch]
S='/tmp/claude-0/s/948675706019/scratchpad/'; out,t0,t1,st=sys.argv[1],*map(int,sys.argv[2:5]); fov,k,x,y,yaw=map(float,sys.argv[5:10]); pit=float(sys.argv[10]) if len(sys.argv)>10 else 6
I=lambda s:cv2.imread(S+'all/f_%04d.jpg'%(s//2+1)); eng=Engine(S+'trk_'+out); f=focal(fov); D={}; cam=np.array([x,y,1.7,yaw,pit,fov,0]); prev=None; seen=None; bad=0
for s in range(t0,t1+(1 if st>0 else -1),st):
    img=I(s); t=time.time()
    if prev is not None:
        p,q,c=match(prev,img); 
        if len(p)>30: d=np.median(q-p,axis=0); cam[3]+=math.degrees(math.atan(d[0]/f)); cam[4]=np.clip(cam[4]+math.degrees(math.atan(d[1]/f)),-25,35)
    cam[2]=1.7; r=solve(eng,img,cam,k=k,rounds=3 if bad or prev is None else 2,name='t'); prev=img; e=r['cam'][2]-r.get('ground',0); ok=r['ok'] and .9<e<2.7 and abs(r['cam'][6])<5
    print(s,'ok ' if ok else 'BAD',r['inl'],r['n'],'med %.1f'%r['res'],np.round(r['cam'][[0,1,3,4,6]],1),'eye %.2f'%e,'%.0fs'%(time.time()-t),flush=True)
    if ok: cam=r['cam'].copy(); bad=0; r.pop('view'); D[s]=r; pickle.dump(D,open(S+out+'.pkl','wb'))
    else: bad+=1
    if bad>6: print('lost'); break
eng.close()
