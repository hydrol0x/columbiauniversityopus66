import sys
b=open(sys.argv[1],'rb').read(); i=8; out=[]
def leb(i):
    r=s=0
    while True:
        c=b[i]; i+=1; r|=(c&127)<<s; s+=7
        if c<128: return r,i
while i<len(b):
    t=b[i]; n,j=leb(i+1)
    if t==10:
        c,k=leb(j)
        for _ in range(c): z,k=leb(k); out.append(z); k+=z
    i=j+n
out.sort(reverse=True); print(len(out),'functions, biggest (kB):',[round(x/1e3) for x in out[:24]],'over 50 kB:',sum(x>5e4 for x in out))
