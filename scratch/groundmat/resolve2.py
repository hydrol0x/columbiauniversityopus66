import subprocess,re
def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
R=(2.0*.02135/(3.85*.0215),2.0*.0416/(2.75*.0375),2.2*.00704/(4.6*.0080)); f=lambda c:c*c*(.3*c+.7)
def t(*c):
    o=[]
    for v,r in zip(c,R):
        y=f(v/255)*r; lo,hi=0,1
        for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<y else (lo,m)
        o.append(round(lo*255))
    return '{%d, %d, %d}'%tuple(o)
print(t(190,168,140),t(186,166,140),t(180,165,145),t(96,108,74))
ed('src/horizon.cpp',[("{190, 168, 140}, {158, 142, 128}, {186, 166, 140}, {180, 165, 145}, {180, 165, 145}}",f"{t(190,168,140)}, {{158, 142, 128}}, {t(186,166,140)}, {t(180,165,145)}, {t(180,165,145)}}}")])
ed('src/b_lerner.cpp',[("m.tint = {96, 108, 74}; m.lathe",f"m.tint = {t(96,108,74)}; m.lathe")])
th=subprocess.run(['git','show','origin/main:src/trees.cpp'],capture_output=True,text=True).stdout
hc=[l for l in th.split('\n') if 'P.name = "hedge_card"' in l]; assert len(hc)==1
k="    // sprays of yew: on the faces"
ed('src/trees.cpp',[(k,hc[0].replace('{ Proto P;','{ Proto P; ',0)+'      // hanging vines on the terrace walls\n'+k)])
ed('src/gate.cpp',[("m.tint = {70, 78, 58}; const float r = balls","m.tint = {}; const float r = balls"),("(hedgeTop - .9f) * .47f}, 16, M_IVY)","(hedgeTop - .9f) * .47f}, 16, M_HEDGE)"),("hedgeTop - .06f}, M_IVY, 0)","hedgeTop - .06f}, M_HEDGE, 0)"),
 ("{uint8_t(v * .86f), v, uint8_t(v * .62f)}, g.range(.55f, .95f)","{uint8_t(v * .90f), v, uint8_t(v * .80f)}, g.range(.8f, 1.3f)"),("g.range(.25f, .5f), g.f()); } }","g.range(.6f, 1.2f), g.f()); } }")])
