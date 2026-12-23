import re
def settle(f, subs):
    s=open(f).read(); bl=list(re.finditer(r'^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n',s,re.S|re.M)); assert len(bl)==len(subs),(f,len(bl)); out='';p=0
    for b,x in zip(bl,subs): out+=s[p:b.start()]+(x(b[1],b[2]) if callable(x) else x); p=b.end()
    open(f,'w').write(out+s[p:])
def rep(s,a,b): assert s.count(a)==1,(a[:70],s.count(a)); return s.replace(a,b)
both=lambda h,t:h+t; ours=lambda h,t:h; theirs=lambda h,t:t
