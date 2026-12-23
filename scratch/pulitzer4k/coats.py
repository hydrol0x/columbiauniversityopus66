import re
p='src/b_pulitzer.cpp'; s=open(p).read()
a='pane(0, std::max(0.f, ze), 0, 18); pane(std::max(0.f, ze), h, 0, 19); pane(-h, std::min(0.f, ze), y1, 18); pane(std::min(0.f, ze), 0, y1, 19);'
assert a in s; s=s.replace(a,re.sub(r'\b19\)','16)',re.sub(r'\b18\)','13)',a)))
s=s.replace('17 a dark room, 18 and 19 the same behind old greenish panes','17 a dark room, 13 a dark room and 16 a drawn blind behind old greenish panes')
s=s.replace('text3d(w, "txt_pz_founded", fp(S, dx[0] + 2.33f, yp - .001f, 43.150f), S.yaw, {150, 140, 132}); text3d(w, "txt_pz_school", fp(S, dx[1] + 1.66f + .56f, yp - .001f, 43.145f), S.yaw, {150, 140, 132}, .90f);','w.put("txt_pz_founder", fp(S, dx[0] + 2.33f, yp - .001f, 43.090f), S.yaw); w.put("txt_pz_school", fp(S, dx[1] + 1.66f + .56f, yp - .001f, 43.085f), S.yaw);')
open(p,'w').write(s)
p='src/b_furnald.cpp'; s=open(p).read()
a='gp(0, std::max(0.f, zs), 0, 18); gp(std::max(0.f, zs), 1, 0, 19); gp(-1, std::min(0.f, zs), .034f, 18); gp(std::min(0.f, zs), 0, .034f, 19);'
assert a in s; s=s.replace(a,re.sub(r'\b19\)','16)',re.sub(r'\b18\)','13)',a)))
s=s.replace('{"fu_pane17", "fu_pane18", "fu_pane19"}; Kit k; k.gl({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, 17 + v)','{"fu_blue", "fu_dark", "fu_shade"}; Kit k; k.gl({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, v == 0 ? 17 : v == 1 ? 13 : 16)').replace('fu_pane17','fu_blue').replace('fu_pane18','fu_dark').replace('fu_pane19','fu_shade')
s=s.replace('t.ex[3] = uint8_t(18 + v); }','t.ex[3] = uint8_t(v ? 16 : 13); }').replace('fu_fan18','fu_fandark').replace('fu_fan19','fu_fanshade')
s=s.replace('17 dark blue mirror, 18 dark room and 19 drawn blind behind old greenish panes','17 dark blue mirror, 13 dark room and 16 drawn blind behind old greenish panes')
open(p,'w').write(s)
p='tools/blender/letters.py'; s=open(p).read()
s=re.sub(r'"txt_pz_founded": .*?"IRON"\), "txt_pz_school": .*?"IRON"\), ','',s); open(p,'w').write(s)
