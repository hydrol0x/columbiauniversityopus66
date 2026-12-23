# expand.py FILE KINDDEFS OUT: the shader as the engine hands it to the compiler (GLSL ES), for finding line numbers
import re,sys,subprocess
R='shaders/'; src=open('src/render.cpp').read()
def ex(f,d=0):
    o=[]
    for l in open(R+f).read().rstrip('\n').split('\n'):
        m=re.match(r'#include "([^"]+)"',l)
        if m and d<4: o+=ex(m.group(1),d+1)
        else: o.append((f,l))
    return o
a=ex('frame.glsl')+ex(sys.argv[1])
for w in sys.argv[2:]:
    n=int(w)
    for h in (0,):
        for i in range(n-1,n+2):
            if 0<=i<len(a): print(i,a[i][0],a[i][1][:300])
print(len(a))
