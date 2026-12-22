import re
pat=r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n'
def res(p,F):
    t=open(p).read(); assert len(re.findall(pat,t,flags=re.S))==len(F),p; it=iter(F); t=re.sub(pat,lambda m:next(it)(m.group(1),m.group(2)),t,flags=re.S); return p,t
def g(a,b):
    B=b.split('\n'); assert 'mat == SETT && gN.z' in a.split('\n')[0]; keep=[l for l in B if l.strip().startswith('if (laid') or l.strip().startswith('else if (laid')]; assert len(keep)==3,[l[:60] for l in B]; return '\n'.join(keep)+'\n'+a
def rep(x,y):
    def f(a,b): assert b.count(x)==1,x; return b.replace(x,y)
    return f
def pav(a,b):
    i=b.index('/* PAVER */'); j=b.index('/* BLUESTONE'); m=re.search(r'/\* PAVER \*/ \{[^}]*\}, ',a).group(0); return b[:i]+m+b[j:]
out=[res('shaders/gbuffer.frag',[g]),res('src/world.cpp',[rep('{M_HERRINGBONE, 1.5026f, 1, 0, 1.f, .93f, 1.12f, 1.62f, 9}','{M_HERRINGBONE, 1.16814f, .74f, 0, 1.f, .95f, .87f, .90f, 9}'),pav,rep('.0f, .0f, .0f, .011f,','.0f, .0f, .0f, .0045f,'),rep('    revsonDeck(w); auto& S','    pavingCovers(w); revsonDeck(w); auto& S')])]
for p,t in out: open(p,'w').write(t)
