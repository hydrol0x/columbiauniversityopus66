import sys,re; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from res import res
def cut(s,a,b=None):          # part of s from the line that starts with a up to the line that starts with b
    i=s.index(a); return s[i:] if b is None else s[i:s.index(b,i)]
def lay(n,a,b):
    print(n,a[:60].strip(),'|',b[:60].strip())
    if n==1: return a
    if n==2: return cut(b,'    t = min','def z_plaza')+cut(a,'def z_plaza')
    if n==3: return b.splitlines(1)[0]+cut(a,'def z_avery')
    if n==4: return a.replace('      # less the screen wall','.difference(R(72.5, 99, 99, 136))      # less a yard ten metres down between Schermerhorn and Fairchild, and the screen wall')
    if n==5: return a.splitlines(1)[0]+b
    if n==6: return cut(a,'BEDS_E','bed(-38, 43.3')+cut(b,'bed(-38, 43.3')
    if n==7: return cut(a,'CHAPEL_LAWNS','# Uris side')+cut(b,'# ---- Uris, the round')
    if n==8: return ''.join(a.splitlines(1)[:2])+cut(b,'stair((-24.3, 65.0')
    if n==9: return cut(a,'# pale stone kerbs')
    if n==10: return a.splitlines(1)[0]+a.splitlines(1)[1]+a.splitlines(1)[2]+"hedge([[-28.5, 27.5], [-37.8, 27.5], [-37.8, 38.2], [-28.5, 38.2], [-28.5, 27.5]], 1.0, .55)\n"+"hedge([[52.9, 63.2], [50.4, 62.4], [47.6, 60.7], [45.6, 58.9], [44.4, 57.1], [43.4, 54.6], [43.1, 52], [43.1, 43.2]], .95, .85); hedge([[45, 39.9], [45, 17]], .9, .85)\n"
    if n==11: return a.replace('pt("curl", XC, 52.3); pt("lion", -48.6, 61.4, 0)','pt("lion", -48.6, 61.4, 90)')
    if n==12:
        for q in ('(-52.6, 78), ','(-52.6, 92), ','(-88, 148), ','(-62, 148), ','(-62, 170), ','(-40, 156), ','(-34, 142), ','(34, 152), ','(34, 168), ','(46, 84), ','(46, 104), '): assert q in a,q; a=a.replace(q,'')
        a=a.replace('(-60, 64), (-90, 64), ','(-60, 64), (-90, 64), (-40.56, 131.73), (-37.6, 138.9), (-29.9, 146.0), (-26.4, 149.65), (-26.5, 160.2), (-25.9, 156.8), (-15.9, 156.8), (16.7, 156.8), (30.9, 156.8), (30.95, 149.5), (31.4, 145.6), (31.2, 160.0), (30.9, 182.76), (36.95, 142.2), ')
        a=a.replace('(37.9, 21.6), ','(37.9, 21.6), ').replace('(37.9, 47), ','(37.9, 47), ')
        return b.splitlines(1)[1]+a
    if n==13:
        for q in ('(-28, 73), ','(-32, 76), ','(28, 73), ','(33, 75), ','(36, 90), ','(36, 104), ','(-64, 168), ','(-46, 136), ','(45, 88), ',', (-38, 74)'): assert q in a,q; a=a.replace(q,'')
        return a
    if n==14:
        for q in ('(-45, 72, 20, "London Planetree"), ','(-46, 142, 12, "Honeylocust"), ','(-46, 163, 14, "Honeylocust"), ','(-50, 159, 16, "Honeylocust"), ','(-55, 155, 14, "Honeylocust"), ','(-76, 143, 12, "Yoshino Cherry"), ','(-76, 159, 12, "Yoshino Cherry"), ',', (-42, 176, 6), (-43, 170, 5)'): assert q in a,q; a=a.replace(q,', (-24.6, 147, 4.6)' if q.startswith(',') else '')
        return a+cut(b,'# north plazas')
    raise 1
res('tools/campus_layout.py',lay); res('tests/walks.txt',lambda n,a,b:a+b)
res('tools/cook_world.py',lambda n,a,b:a.replace('"courtbrick","palestone"]','"courtbrick", "palestone", "panel", "plaza"]'))
res('src/campus.cpp',lambda n,a,b:a.replace('runOwn(w, 0)','buildUpperCampus(w); runOwn(w, 0)'))
res('src/props.cpp',lambda n,a,b:a.replace('vec2{-6, 66}, ','').replace('vec2{-46, 70}, ',''))
res('src/world.h',lambda n,a,b:a+b)
def wc(n,a,b):
    a=a.replace('{"flagstone", M_ASPHALT}','{"flagstone", M_ASPHALT}, {"panel", M_CONCRETE}, {"plaza", M_ASPHALT}').replace(' : kv.first == "palestone"',' : kv.first == "panel" ? Tint{255, 249, 236} : kv.first == "plaza" ? Tint{255, 232, 228} : kv.first == "palestone"'); assert a.count('"plaza"')==2; return a
res('src/world.cpp',wc)
