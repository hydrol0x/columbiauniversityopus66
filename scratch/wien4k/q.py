import numpy as np,sys
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/wien4k/lid.npy')
def R(n,x0,y0,x1,y1,z0=-9e9):
    m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,2]>z0); z=A[m,2]
    if len(z)==0: print(n,'none'); return
    h,e=np.histogram(z,bins=np.arange(np.floor(z.min()),z.max()+.2,.1)); k=np.argsort(-h)[:4]
    print(f'{n:28} n{len(z)} pct 2/10/50/90/98/100:',np.round(np.percentile(z,[2,10,50,90,98,100]),2),' peaks',[(round(float(e[i]),1),int(h[i])) for i in sorted(k)])
if __name__=='__main__':
    R('N pav roof',233,-38,246,-30); R('N pav N parapet',233,-29.4,246,-28.4); R('N pav W parapet',231.5,-38,232.6,-30)
    R('S pav roof',233,-88.5,240,-81); R('S pav S parapet',233,-90.5,246,-89.2); R('S pav bulkhead',241,-84.5,247,-81)
    R('tower roof N',238,-52,246,-42); R('tower roof S',238,-78,246,-70); R('tower W parapet',235.4,-75,236.4,-42);R('tower E parapet',247.3,-52,248.6,-42);R('penthouse',238.5,-63,242.5,-55); R('ph e',243.5,-62,245.2,-56.5)
    R('arcade roof',233.6,-54,235.2,-42); R('arcade balust',232.3,-54,233.2,-42); R('portal',231,-64.5,235,-54.5); R('arcade roof S',233.6,-77,235.2,-66);R('arcade balust S',232.3,-77,233.2,-66)
    R('NW pav roof',223.5,-38,230.5,-30); R('NW pav N bal',222.5,-29.4,231,-28.4); R('NW pav W bal',221.4,-38,222.3,-30); R('NW pav S bal',223,-40.3,230,-39.2)
    R('E annex roof',249,-54,252.6,-39);R('E annex N',249,-37.5,252,-34.6);R('E annex E par',252.6,-54,253.4,-39); R('gap area',254,-54,256.5,-40); R('gap N',253,-37,256.5,-33.5)
    R('Fac N terrace',259,-30,272,-28.8); R('Fac roof W slope',259,-41,264,-32); R('fac penth',258.5,-51.5,264,-43); R('Fac bow',267,-57,273,-52); R('fac E cornice',281,-52,283,-30); R('fac chimney',274.8,-35,276.8,-29.5); R('Fac mid',265,-42,274,-36); R('Fac mid2',277,-48,279,-32); R('Fac S terr',258.4,-56,264.6,-53.4); R('fac E steps',283.4,-53,285.5,-29)
    R('Pres roof',273,-89,282,-84); R('pres N',276,-72,281,-67); R('Pres mid',273,-81,280,-75); R('Pres E par',282,-89,283.2,-67); R('Pres S par',272,-90.7,282,-89.8); R('Pres W wing',265,-71.5,270.5,-67); R('Pres W',270.6,-89,271.6,-75)
