import struct,numpy as np
b=open('/home/user/columbiauniversityopus66/assets/world/terrain.bin','rb').read(); o=0; G=[]
for k in range(2):
    x0,y0,st,w,h=struct.unpack_from('<fffii',b,o); print(x0,y0,st,w,h); o+=20
    try: a=np.frombuffer(b,'<f4',w*h,o).reshape(h,w); o+=4*w*h
    except Exception as e: print(e)
    G.append((x0,y0,st,a))
def at(x,y,g=0): x0,y0,st,a=G[g]; return a[int((y-y0)/st),int((x-x0)/st)]
if __name__=='__main__':
    for y in range(-120,-200,-6): print(y,[round(float(at(x,y)),2) for x in range(-126,-56,5)])
