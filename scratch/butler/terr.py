import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/assets/world/terrain.bin','rb').read(); p=0; g=[]
for _ in range(2):
    x0,y0,st,w,h=struct.unpack_from('<fffii',d,p); p+=20; z=np.frombuffer(d,'<f4',w*h,p).reshape(h,w); p+=w*h*4; g.append((x0,y0,st,w,h,z))
def at(x,y):
    x0,y0,st,w,h,z=g[0]; u=(x-x0)/st; v=(y-y0)/st; i=int(u); j=int(v); a=u-i; b=v-j
    return (z[j,i]*(1-a)+z[j,i+1]*a)*(1-b)+(z[j+1,i]*(1-a)+z[j+1,i+1]*a)*b
if __name__=='__main__':
    print([q[:5] for q in g])
    for y in (-105,-118,-125,-132,-145,-160,-175,-188,-193,-198,-203,-207,-230,-262): print(y,[round(float(at(x,y)),2) for x in (-60,-46,-35,-20,-7,-.5,6,20,35,46,60)])
