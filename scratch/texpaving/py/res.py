import re,sys; sys.path.insert(0,sys.path[0]); from mrg3 import *
p='src/world.cpp'; t=open(p).read(); C=re.findall(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',t,re.S); assert len(C)==3
o1,t1=[c.rstrip('\n').split('\n') for c in C[0]]; assert len(o1)==2 and len(t1)==2; f=lambda s:re.sub(r'/\* (DECKBRICK|TANPAVER) \*/ \{[^{}]*\}','',s); q=lambda s:re.sub(r'/\* BANK.*?\*/ \{[^{}]*\}','',f(s)); assert q(o1[0])==q(t1[0]),(q(o1[0]),q(t1[0])); row=t1[0]
for n in ('DECKBRICK','TANPAVER'): e=re.search(r'/\* '+n+r' \*/ \{[^{}]*\}',o1[0]).group(0); row,k=re.subn(r'/\* '+n+r' \*/ \{[^{}]*\}',lambda m:e,row); assert k==1
bl=lambda s:re.search(r'/\* BURLAP \*/ \{[^{}]*\}',s).group(0); assert bl(o1[1])==bl(t1[1])
kd=lambda s:re.search(r'= \{(.*?)\}',s).group(1).split(', '); d=kd(C[1][1]); d[7]='.0045f'; r2=C[1][1].replace(', '.join(kd(C[1][1])),', '.join(d))
r3=C[2][1]; assert r3.count('{"bluestone", M_PAVER}')==1; r3=r3.replace('{"bluestone", M_PAVER}','{"bluestone", M_BLUESTONE}'); R=iter([row+'\n'+t1[1]+'\n',r2,r3])
t=re.sub(r'<<<<<<< HEAD\n.*?>>>>>>> origin/main\n',lambda m:next(R),t,flags=re.S); assert '<<<<' not in t; open(p,'w').write(t)
p='shaders/gbuffer.frag'; t=open(p).read(); C=re.findall(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',t,re.S); print(len(C),'in gbuffer'); R=[]
for o,h in C:
    if 'if (brk)' in o: L=h.split('\n'); k=[l for l in L if 'if (pk > 0.)' in l]; assert len(k)==1; L.remove(k[0]); print('dropped:',k[0][:160]); R.append(o+'\n'.join(L))
    else: print('--ours',o[:500],'--theirs',h[:500]); R.append(None)
if None not in R: it=iter(R); t=re.sub(r'<<<<<<< HEAD\n.*?>>>>>>> origin/main\n',lambda m:next(it),t,flags=re.S); assert '<<<<' not in t; open(p,'w').write(t); print('ok')
