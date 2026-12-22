import json,struct,numpy as np,shapely,sys
R=json.load(open('riverside/out/riverside.json'))
d=open('riverside/out/riverside_z.bin','rb').read();x0,y0,st,w,h=struct.unpack_from('<fffii',d);Z=np.frombuffer(d,np.float32,w*h,20).reshape(h,w)
D=np.load('riverside/raw/dem05.npy')
def z(x,y): return D[int(round((y+720)/.5)),int(round((x+660)/.5))]
def P(r): return shapely.Polygon(r[0],r[1:]).buffer(0)
L=[]
for q in R['parkway']: L+=[(q['name'],P(r)) for r in q['polys']]
for k,f in(('paths',lambda q:'path '+q['mat']+(' '+q['name'] if 'name' in q else '')),('missing',lambda q:'RSD '+q['mat']+(' '+q.get('top','') ))): L+=[(f(q),P(q['rings'])) for q in R[k]]
L+=[('riprap',P(r)) for r in R['shore']['riprap']]+[('court '+q['kind'],shapely.Polygon(q['p'])) for q in R['courts']]+[('playground '+q['name'],P(q['rings'])) for q in R['playgrounds']]+[('building '+q['name'],P(q['rings'])) for q in R['structures'] if 'rings' in q]+[('lawn',P(q['rings'])) for q in R['lawns']]+[('woods',P(q['rings'])) for q in R['woods']]
T=shapely.STRtree([g for _,g in L])
for nm,y in(('108',-690),('110',-600),('112',-440),('113',-350),('115',-200),('116',-100),('117',20),('119',130),('120-1',250),('122',400),('123',455),('124',600)):
    seg=[]
    for x in np.arange(-575,-300,.5):
        i=T.query(shapely.Point(x,y),'intersects');n=L[min(i)][0] if len(i) else '-'
        if not seg or seg[-1][0]!=n: seg.append([n,x,x])
        seg[-1][2]=x+.5
    print('##',nm,'y',y);print('; '.join(f"{n} {a:.0f}..{b:.0f} ({z(a+.25,y):.1f}->{z(b-.25,y):.1f})" for n,a,b in seg if b-a>.9 and not(n=='-' and a<-562)))
t=open('/home/user/columbiauniversityopus66/assets/world/terrain.bin','rb').read();X0,Y0,S,W,H=struct.unpack_from('<fffii',t);N=np.frombuffer(t,np.float32,W*H,20).reshape(H,W)
gx,gy=np.meshgrid(x0+np.arange(w)*st,y0+np.arange(h)*st);u,v=(gx-X0)/S,(gy-Y0)/S;i,j=np.clip(u.astype(int),0,W-2),np.clip(v.astype(int),0,H-2);a,b=u-i,v-j
O=(N[j,i]*(1-a)+N[j,i+1]*a)*(1-b)+(N[j+1,i]*(1-a)+N[j+1,i+1]*a)*b;E=O-Z;print('terrain.bin',X0,Y0,S,W,H)
for a0,b0,n in((-555,-505,'parkway'),(-505,-480,'embankment'),(-480,-445,'lower level'),(-445,-385,'slope'),(-385,-362,'upper path'),(-362,-335,'promenade'),(-335,-300,'drive')):
    m=(gx>=a0)&(gx<b0);e=E[m];print(n,'mean %.2f rms %.2f p5 %.1f p95 %.1f max|%.1f|'%(e.mean(),np.sqrt((e**2).mean()),*np.percentile(e,(5,95)),abs(e).max()))
