# retint.py FILE NAME r g b: multiplies the linear colour of the tint constant NAME{..} in FILE by r g b (as shaders/gbuffer.frag decodes tints)
import re,sys
def lin(v): v/=255; return v*v*(.3*v+.7)
def enc(l):
    a,b=0,1.6
    for _ in range(50):
        m=(a+b)/2; a,b=(m,b) if m*m*(.3*m+.7)<l else (a,m)
    return m*255
def scale(t,f): return [enc(lin(v)*k) for v,k in zip(t,f)]
if __name__=='__main__':
    for l in sys.stdin:
        q=l.split('#')[0].split()
        if not q: continue
        p,n,f=q[0],q[1],[float(v) for v in q[2:5]]; t=open(p).read(); r=re.compile(r'\b'+n+r'(\{| = \{)(\d+), ?(\d+), ?(\d+)\}'); m=r.findall(t); assert len(m)==1,(p,n,m)
        o=[int(v) for v in m[0][1:]]; e=scale(o,f); c=[min(255,round(v)) for v in e]; t=r.sub(lambda k:n+k.group(1)+'%d, %d, %d}'%tuple(c),t); open(p,'w').write(t); print(p,n,o,'->',c,'CLIPPED %s'%[round(v) for v in e] if max(e)>256 else '')
