import re,sys
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a37f5a99f6052d3f0/src/b_casa.cpp'; P='/tmp/claude-0/s/948675706019/scratchpad/casa4k/py/'
import subprocess
s=subprocess.check_output(['git','-C',W.rsplit('/',2)[0],'show','HEAD:src/b_casa.cpp']).decode()
R=lambda n:open(P+n).read()
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:80],s.count(a)); s=s.replace(a,b)
rep("TILE{134, 95, 90}","BRK{246, 236, 226}, BRK2{214, 200, 188}, TILE{134, 95, 90}")
cut("void courses(","void sash(",R('new1.txt'))
cut("void frameR(","void balu(",R('new2.txt'))
i=s.index("void parts(World& w) {"); j=s.index('    add(w, "ci_6", 63.30f'); s=s[:i]+R('new3.txt')+s[j:]
rep("v.ex[0] = 128; v.ex[1] = 0; v.ex[3] = 0; }","v.ex[0] = 128; v.ex[1] = 0; v.ex[3] = v.mat == L ? 3 : 0; }")
rep("if (m == M_LIMESTONE && ch > 0) { v.ex[3] = uint8_t(ch * 100); v.ex[1] = uint8_t(ph * 255); }","if (m == M_LIMESTONE) { v.ex[3] = ch > 0 ? uint8_t(ch * 100) : 3; v.ex[1] = ch > 0 ? uint8_t(ph * 255) : 0; }")
cut("void strip(","void rust(",R('new4.txt'))
# west front
a='std::vector<Opening> ar; for (float x : AX)'; i=s.index(a); j=s.index('upper(F, {EX[0], EX[1]}',i)
s=s[:i]+'''const float tb = 52.60f; std::vector<Opening> ar; for (float x : AX) ar.push_back(op(x, CAP, 51.075f, .975f, true)); stones(F, e0, e1, 47.0f, tb, ar); for (int s = 0; s < 2; s++) { float a = s ? e1 : 0, c = s ? LW : e0; stones(F, a, c, 47.0f, 50.0f, {op(EX[s], CAP, 49.40f, .61f)}); stones(F, a, c, 50.0f, tb, {op(EX[s], 50.475f, 51.30f, .555f)}); F.put("ci_2r", EX[s], (CAP + 49.40f) / 2, 1.22f, 2.3f, 0, pane(50 + s)); F.put("ci_mz", EX[s], 50.89f, 1.11f, .83f, 0, pane(52 + s)); } for (float x : AX) F.put("ci_2a", x, (CAP + 51.075f) / 2, 1.95f, 3.975f, 0, pane(60 + int(x)));
    '''+s[j:]
i=s.index('for (float x : EX) { panel(F, x - 1.60f'); j=s.index('\n',i)
s=s[:i]+'for (float x : EX) { panel(F, x - 1.60f, x - .88f, 0); panel(F, x + .88f, x + 1.60f, 0); } panel(F, AX[0] - 1.62f, AX[0] - .88f, 0); panel(F, AX[4] + .88f, AX[4] + 1.62f, 0); for (int k = 0; k < 4; k++) panel(F, AX[k], AX[k + 1], 1);'+s[j:]
rep("upper(F, {EX[0], EX[1]}, {AX[0], AX[1], AX[2], AX[3], AX[4]}, 0, LW, 0);","panels(w); upper(F, {EX[0], EX[1]}, {AX[0], AX[1], AX[2], AX[3], AX[4]}, 0, LW, 0);")
cut("void southFront(","// Mission tiles",R('new5.txt'))
cut("void dormer(","void belvedere(",R('new6.txt'))
i=s.index('for (float s : {AX[0], AX[4]}) dormer'); j=s.index('\n',i)
s=s[:i]+'''for (float s : {AX[0], AX[4]}) dormer(w, X0 + .55f, Y1 - s, -PI / 2, at(.55f), false, true);
    for (int e = 0; e < 8; e++) if (e != 5) dormer(w, X1 - .30f, Y0 + 3.55f + 3.293f * e, PI / 2, at(.30f), e == 3); for (float y : {-5.2f, -1.9f, 8.0f}) { boxW(w, {X1 - 1.75f, y - .24f, at(1.4f) - .1f}, {X1 - 1.15f, y + .24f, 67.25f}, M_COPPER, VERD, 16); boxW(w, {X1 - 1.80f, y - .28f, 67.25f}, {X1 - 1.10f, y + .28f, 67.32f}, M_COPPER, VERD, 0); }      // sheet-metal ventilators between them'''+s[j:]
open(W,'w').write(s)
