import subprocess,tempfile,os,re
P='/tmp/claude-0/s/948675706019/scratchpad/plants2'
def res(f,fn):
    t=[]
    for n in (2,1,3):
        p=tempfile.mktemp(dir=P); open(p,'w').write(subprocess.run(['git','show',f':{n}:{f}'],capture_output=True,text=True).stdout); t.append(p)
    o=subprocess.run(['git','merge-file','-p','--diff3',*t],capture_output=True,text=True).stdout.split('\n'); [os.remove(p) for p in t]
    out=[];i=0;h=0
    while i<len(o):
        if o[i].startswith('<<<<<<<'):
            h+=1; a=[];b=[];c=[];cur=a;i+=1
            while not o[i].startswith('>>>>>>>'):
                if o[i].startswith('|||||||'): cur=b
                elif o[i].startswith('======='): cur=c
                else: cur.append(o[i])
                i+=1
            r=fn(h,'\n'.join(a),'\n'.join(b),'\n'.join(c)); 
            if r is not None: out.append(r)
        else: out.append(o[i])
        i+=1
    s='\n'.join(out); assert '<<<<<<<' not in s; open(f,'w').write(s); print(f,h)
def rp(s,a,b,c=1):
    assert s.count(a)==c,(s.count(a),a[:90]); return s.replace(a,b)
def sh(h,a,b,c):
    k=c.index('ever(w, "yewball"'); e=c.index('ever(w, "yewegg"',k); return rp(a,'ever(w, "yewegg"',c[k:e]+'ever(w, "yewegg"')
res('src/area_shrubs.cpp',sh)
def se(h,a,b,c):
    if h==1: return rp(rp(c,'{1.f, -1.f}','{-1.f}'),' for (int h = 0; h < 2; h++)','      /* the north side: area_beds.cpp */ for (int h = 0; h < 2; h++)')
    L=c.split('\n'); O=a.split('\n'); return L[0]+'\n'+O[1]
res('src/area_southeast.cpp',se)
def uc(h,a,b,c):
    if h==1: return a+'\n'+c
    if h==2:
        L=c.split('\n'); return '\n'.join(re.sub(r'shrub\(m, \{0, 0, [\d.]+f\}, [^;]*\); ','',l) for l in L)
    if h==3: return rp(c,'place(w, "uc_planter", q.x, q.y, q.z);','place(w, "uc_planter", q.x, q.y, q.z), vase(w, q.x, q.y, w.groundZ(q.x, q.y) + .82f, .85f, 2.0f);')
    if h==4: return '\n'.join(re.sub(r'for \(auto& q : std::vector<vec3>\{\{-34\.9f, 167.*?place\(w, "uc_tablelong", q\.x, q\.y, q\.z\); ','',l) for l in a.split('\n')).replace('w.groundZ(-28.0f, 171.6f) + 1.0f, .95f, 2.25f','w.groundZ(-28.0f, 171.6f) + .82f, .85f, 2.0f')
    return '    lionCourt(w);'
res('src/area_uppercampus.cpp',uc)
res('src/b_hartley.cpp',lambda h,a,b,c: rp(rp(c,'plant(w, "holly", 97.15f, -188.62f, 1.26f, 3.67f)','plant(w, "hollymound", 97.15f, -188.62f, 1.34f, 3.45f)'),'plant(w, "holly", 97.12f, -193.58f, 1.29f, 3.74f)','plant(w, "hollymound", 97.12f, -193.58f, 1.36f, 3.5f)'))
def bp(h,a,b,c):
    if h==1: return 'int coverKind(float x, float y);      // cover.cpp\n'+c
    if h==2: return a.split('\n')[0]+'\n'+c.split('\n')[1]
    return rp(a,'uint8_t(215 + g.i(40))','uint8_t((215 + g.i(40)) * shade)')
res('src/b_planting.cpp',bp)
res('src/b_pulitzer.cpp',lambda h,a,b,c: a[:len(a)-len(a.lstrip())]+a.lstrip()[a.lstrip().index('for (float'):] if a.lstrip().startswith('for (vec2 p') else a)
res('src/cover.cpp',lambda h,a,b,c: rp(c,'y < -208 &&','y < -218.5f &&'))
res('src/trees.cpp',lambda h,a,b,c: rp(c,'makeConifer(w);','coniferProtos(w);'))
def ly(h,a,b,c):
    if h==3: return '\n'.join([rp(a.split('\n')[0],'(-68, -6, 5), ','')]+c.split('\n')[1:])
    return c
res('tools/campus_layout.py',ly)
