import re
PAT=r'<<<<<<< [^\n]*\n(.*?)\|\|\|\|\|\|\| [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n'
def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
def go(f,fs):
    t=open(f).read(); i=iter(fs); t=re.sub(PAT,lambda m: next(i)(m[1],m[3]),t,flags=re.S); assert next(i,None) is None and '<<<<<<<' not in t and '>>>>>>>' not in t; open(f,'w').write(t)
go('src/area_plates.cpp',[lambda o,t: rep(t,'on("way_pupin", -44.0f, 151.9f, 45);','on("way_pupin", -44.0f, 151.9f, 45, .78f);')])
go('src/area_posts.cpp',[lambda o,t: rep(t,'put(w, "map_stand", -44.0f, 151.9f, 45);','put(w, "map_stand", -44.0f, 151.9f, 45, {}, .78f);')])
go('src/cover.cpp',[lambda o,t: rep(t,'x < -57.1f && y > 125.1f','x < -53.0f && y > 124.4f')])
go('tests/walks.txt',[lambda o,t: o+t])
go('tools/cook_world.py',[lambda o,t: rep(o,'"bandr"]','"bandr", "chapelwalk"]')])
def h1(o,t):
    L=t.split('\n'); assert 'streaks(w, {-48.41f' in L[3]; return '\n'.join([L[0],L[1],L[2]+' }',''])
def h3(o,t):
    i=t.index('for (float y : {157.5f, 159.45f})'); j=t.index('    for (float y : {149.9f, 151.5f'); O=o.split('\n'); assert 'loopRail' in O[0] and 'loopRail' in O[1]; return '    '+t[i:j]+'\n'.join(O[1:])
def h5(o,t):
    o=rep(o,'{-41.95f, 73.4f, 0}','{-41.9f, 70.3f, 0}'); L=o.split('\n'); assert '"uc_table"' in L[1]; del L[1]; o='\n'.join(L)
    return rep(o,'{-43.3f, 78.4f, 90}, {-43.1f, 77.15f, 90}, {-43.05f, 75.9f, 90}, {-43.15f, 74.7f, 90}','{-37.9f, 66.84f, 90}, {-36.5f, 66.95f, 90}, {-35.2f, 67.0f, 90}')
def h6(o,t):
    L=t.split('\n'); i=L[1].index('for (const char* q'); return L[0]+'\n    '+L[1][i:]+'\n'
go('src/area_uppercampus.cpp',[lambda o,t:'',h1,lambda o,t:o,h3,lambda o,t:t,h5,h6])
def c1(o,t): return rep(o,'(-46.4, 142.1, 11, "Purple Plum")','(-46.4, 142.1, 11, "Purple Plum|h6.5 =Japanese Maple")')
def c2(o,t):
    T=t.split('\n'); O=o.split('\n'); assert 'Kwanzan' in T[1]; return '\n'.join([rep(O[0],'(-68, -6, 5), ',''),T[1],rep(O[1],'(-44.5, 174, 9, "Yoshino Cherry")','(-44.5, 174, 9, "Japanese Maple|h4.8")'),O[2],''])
def c3(o,t): L=t.split('\n'); assert L[3].startswith('strip(-36.5'); return '\n'.join(L[:3]+[''])
go('tools/campus_layout.py',[lambda o,t:o,c1,c2,c3])
