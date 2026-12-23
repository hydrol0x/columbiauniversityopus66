import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from frame_e import *
E0=[E(1622,'h1')[0]]; print({k:np.exp(v).round(2) for k,v in E0[0].items()}); e=E0[0].get('pale walls',E0[0]['all'])
boxes(S+'colour/'+(sys.argv[1] if len(sys.argv)>1 else 'c4')+'/a1622.jpg',1622,[('house',(60,250,240,320),(60,250,240,320)),('house2',(1000,500,1040,700),(1000,500,1040,700)),('house3',(600,120,760,180),(600,120,760,180)),('urn',(500,470,560,520),(560,610,640,640))],'h',e)
X=load(S+'colour/g/h1','tour_1622*'); BN=names(); K=np.stack([X['m'],X['b']],1); u,i,n=np.unique(K,axis=0,return_inverse=True,return_counts=True); i=i.ravel()
for j in np.argsort(-n)[:10]: print(N[u[j][0]],u[j][1],BN.get(u[j][1]),n[j],np.median(X['x'][i==j],0).round(0),np.median(X['a'][i==j],0).round(3))
