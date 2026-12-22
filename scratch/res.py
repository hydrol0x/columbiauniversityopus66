import re,sys
def res(p,f):
    s=open(p).read(); n=0
    def g(m):
        nonlocal n; n+=1; return f(n,m.group(1),m.group(2))
    s=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',g,s,flags=re.S); open(p,'w').write(s); print(p,n)
