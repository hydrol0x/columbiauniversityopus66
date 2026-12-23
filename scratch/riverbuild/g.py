import struct,numpy as np
def load(path='assets/world/ground.bin'):
    d=open(path,'rb').read(); p=0; G={}
    n=struct.unpack_from('<i',d,p)[0]; p+=4
    for k in range(n):
        L=d[p]; nm=d[p+1:p+1+L].decode(); p+=1+L; t=struct.unpack_from('<i',d,p)[0]; p+=4
        G[nm]=np.frombuffer(d,np.float32,t*9,p).reshape(-1,3,3); p+=t*36
    n=struct.unpack_from('<i',d,p)[0]; p+=4
    C=np.frombuffer(d,np.float32,n*8,p).reshape(-1,8); return G,C
if __name__=='__main__':
    G,C=load()
    for nm,a in G.items():
        if not len(a): continue
        m=a.mean(1); s=m[:,0]<-300
        if s.any():
            q=m[s]; e=a[s]; ar=np.abs((e[:,1,0]-e[:,0,0])*(e[:,2,1]-e[:,0,1])-(e[:,1,1]-e[:,0,1])*(e[:,2,0]-e[:,0,0])).sum()/2
            print(nm,len(a),'west',s.sum(),'x %.0f %.0f y %.0f %.0f area %.0f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),ar))
    s=(C[:,0]<-300); print('curb',len(C),s.sum())
    # raster of categories
    from PIL import Image,ImageDraw
    S=2; W=(640-240)*S; H=1400*S; im=Image.new('RGB',(W,H),(255,255,255)); dr=ImageDraw.Draw(im)
    col=dict(road=(90,90,90),sidewalk=(190,190,220),curb=(255,0,0),yard=(230,210,160),parkgrass=(120,200,120),parkpath=(255,160,60),paint=(255,255,0),median=(0,120,0),crosswalk=(255,255,0))
    for nm in ['yard','parkgrass','parkpath','sidewalk','road','curb','paint','median']:
        for t in G[nm]:
            if t[:,0].min()<-240: dr.polygon([((x+640)*S,(700-y)*S) for x,y,_ in t],fill=col[nm])
    im.crop((0,0,W,H//2)).save('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/oldN.png'); im.crop((0,H//2,W,H)).save('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/oldS.png')
