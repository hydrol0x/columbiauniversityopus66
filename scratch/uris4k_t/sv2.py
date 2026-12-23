import sys; fn=sys.argv[1]
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sp.py').read())
x=np.load(D+fn) if fn!='-' else x0; out=[]; print(cost2(x,True,out)); R=[]
for q,l,im,b,a in out:
    lo,hi=np.percentile(l[a],[2,98]); f=np.where(a,np.clip((l-lo)/(hi-lo),0,1),.35); g=np.where(b,np.clip((im-lo)/(hi-lo),0,1),.35); t=np.hstack([f,g])[20:150]; t=cv2.resize((t*255).astype(np.uint8),None,fx=2,fy=2); cv2.putText(t,q,(4,14),0,.5,255,1); R.append(t)
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/uris4k/v1.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,10,2)]))
