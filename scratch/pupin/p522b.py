from pose import *
E=[-46.175,-43.325,-40.475,-37.625]; C=[]
for x,u in zip(E,(846,918,990,1064)): C.append(((x,179.98,65.1),(u,286)))
for x,u in zip(E,(837,913,988,1065)): C.append(((x,179.98,51.12),(u,640)))
for x,u in zip(E[2:],(988,1066)): C.append(((x,179.98,47.62),(u,739)))
for k,u,h in ((4,759,318),(3,690,319),(2,622,320),(1,555,321),(0,487,322),(-1,422,325)): C.append(((-62.8+3.13*k,182.98,65.1),(u,h)))
C.append(((-35.0,179.49,68.6),(1130,197)))
P=np.array([a for a,b in C]); uv=np.array([(b[0]/3,b[1]/3) for a,b in C])
c,r=solve2(P,uv,[-39.4,140,49.7,108.4,6,55.5,.25]); print(c.round(2),np.abs(r).mean().round(2)); print(r.round(1).tolist())
d=json.load(open('cams.json')); d['522']=list(map(float,c)); json.dump(d,open('cams.json','w'))
def px(x,y,z): p,_=v.project(np.array([[x,y,z]],float),c,v.K1); return (p[0]*4).round(0)
# where on the porch planes do the picture's edges fall
B=v.basis(c[3],c[4],c[6])
for Y in (176.2,178.0):
    print('plane y',Y,{u:round(float(min(np.linspace(-72,-36,3601),key=lambda x:abs(px(x,Y,48)[0]-u))),2) for u in (340,380,480,525,580,625,640,665,745,800,870,885,930,1270)})
print('fascia z at y 176.1', [(x,round(float(min(np.linspace(47,54,701),key=lambda z:abs(px(x,176.1,z)[1]-h))),2)) for x,h in ((-66,845),(-66,880),(-62,855),(-62,890))], 'corners',px(-68.2,176.1,50.5),px(-58,176.1,50.5),px(-52,177.9,50.5),px(-52,178,47))
