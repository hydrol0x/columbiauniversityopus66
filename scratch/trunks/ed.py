def ed(p,l):
    s=open(p).read()
    for a,b in l:
        assert a in s,(p,a[:100]); s=s.replace(a,b,1)
    open(p,'w').write(s)
