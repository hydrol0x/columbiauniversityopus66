p='src/court_kit.h'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert a in t,a[:100]; t=t.replace(a,b,n)
i=t.index('// carved limestone model in the pale trim stone'); j=t.index('// stains: every corner')
t=t[:i]+'''// carved limestone model in the pale trim stone, coloured by its tint: the soot baked into it is lifted (exponent g, never darker than lo); dy < 1 flattens the relief
inline std::string stone(World& w, const std::string& a, float g = .6f, float lo = .5f, float dy = 1, Mat m = M_PALESTONE, Mat from = M_LIMESTONE) {
    const std::string n = "ck_" + a; const int k = w.proto(a); if (k < 0 || w.proto(n) >= 0) return k < 0 ? a : n; Proto p = w.protos[size_t(k)]; p.name = n;
    for (auto& l : p.lod) for (auto& v : l.v) { v.p.y *= dy; if (v.mat == from) { v.mat = m; v.ex[1] = 255; for (int c = 0; c < 3; c++) v.c[c] = uint8_t(255 * (lo + (1 - lo) * std::pow(v.c[c] / 255.f, g))); } } w.addProto(std::move(p)); return n;
}
// the same sash painted white: brighter than M_SASH can be
inline std::string white(World& w, const std::string& a) { const std::string n = "wh_" + a; const int k = w.proto(a); if (k < 0 || w.proto(n) >= 0) return k < 0 ? a : n; Proto p = w.protos[size_t(k)]; p.name = n; for (auto& l : p.lod) for (auto& v : l.v) if (v.mat == M_SASH) { v.mat = M_PAINT; v.ex[1] = 255; } w.addProto(std::move(p)); return n; }
'''+t[j:]
R('b.tint = {104, 106, 110}; for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 7; k++) b.box({s > 0 ? .328f : -.333f, -.33f + k * .036f, .08f}, {s > 0 ? .333f : -.328f, -.312f + k * .036f, .35f}, M_PAINT, s > 0 ? 1 : 2);','b.tint = {150, 152, 154}; for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 4; k++) b.box({s > 0 ? .328f : -.332f, -.30f, .10f + k * .05f}, {s > 0 ? .332f : -.328f, -.12f, .112f + k * .05f}, M_PAINT, s > 0 ? 1 : 2);')
R('.545f + .013f * std::sin(q * 31.f) + .008f *','.55f + .019f * std::fabs(std::sin(q * 31.f)) + .010f *')
open(p,'w').write(t)
p='src/b_fayerweather.cpp'; t=open(p).read()
R('BK{226, 214, 212}, ST{236, 226, 210}, STD{222, 206, 178}, STB{230, 219, 203}, STP{224, 208, 188}, OC{196, 166, 118}','BK{246, 240, 230}, ST{227, 218, 203}, STD{186, 168, 141}, STB{230, 219, 203}, STP{216, 202, 184}, OC{206, 182, 146}')
R('return ck::stone(w, n, n == "fw_console" ? .8f : .5f); }','return n == "fw_console" ? ck::stone(w, n, .8f, .15f) : n == "fw_garland" ? ck::stone(w, n, .4f, .74f) : n == "fw_wreath" ? ck::stone(w, n, .5f, .62f) : n == "fw_rwreath" || n == "fw_ovalatt" ? ck::stone(w, n, .6f, .45f, .62f) : ck::stone(w, n, .5f, .5f); }')
R('w.put("txt_fw_name", fp(s.f, x, y - .101f, ZF + 4.19f), s.f.yaw);','w.put(ck::stone(w, "txt_fw_name", .7f, .2f), fp(s.f, x, y - .101f, ZF + 4.19f), s.f.yaw, 0, 0, STD);')
# order: frieze and hood in the crown proto
i=t.index('        v0 = b.v.size(); b.box({-1.58f, -.12f, 3.83f}'); j=t.index('    proto(w, "fw_crown"'); k=t.index('\n',j); fr=t[i:j]
fr=fr.replace('        v0 = b.v.size(); b.box({-1.58f','size_t v0 = 0; b.box({-1.58f',1).rstrip(); assert fr.endswith('});'); fr=fr[:-3]
cr=t[j:k]; cr=cr.replace('{ ledge(b,','{ '+fr+' v0 = b.v.size(); ledge(b,',1).replace('ck::dye(b, 0,','ck::dye(b, v0,')
t=t[:i]+'});\n'+cr+t[k:]
R('return blend({250, 246, 238}, {206, 182, 146}, p.z / 3.6f); });','return blend({255, 252, 246}, {236, 222, 200}, p.z / 3.6f); });')
R('return blend({232, 212, 178}, {184, 150, 100}, p.z / 3.4f);','return blend({255, 250, 240}, {226, 206, 172}, p.z / 3.4f);')
R('return blend({250, 242, 226}, {204, 178, 136}, p.z / 3.4f);','return blend({255, 252, 246}, {240, 226, 202}, p.z / 3.4f);')
R('p.z > 3.742f ? Tint{226, 214, 194} : p.z > 3.63f ? SOOT : p.z > 3.53f ? Tint{160, 134, 98} : Tint{214, 192, 156};','p.z > 3.742f ? Tint{246, 240, 230} : p.z > 3.63f ? Tint{122, 112, 102} : p.z > 3.53f ? Tint{196, 178, 150} : Tint{226, 210, 184};')
R('p.z > 3.99f ? Tint{216, 198, 166} : Tint{176, 146, 104};','p.z > 3.99f ? Tint{236, 226, 208} : Tint{188, 168, 140};')
R('blend(OC, {164, 138, 100}, (p.z - z0) / (z1 - z0))','blend(OC, {178, 154, 120}, (p.z - z0) / (z1 - z0))')
R('blend({214, 188, 142}, {178, 148, 104}, (z - .5f) / .5f)','blend({216, 194, 160}, {180, 156, 122}, (z - .5f) / .5f)')
R('SOOT{92, 86, 82}','SOOT{104, 97, 92}')
# returns of the projecting middle
R('    if (wrapL) { b.tint = ST; for','    if (yb > .1f) { off(w); Side r = s; r.f.len = yb; r.f.o = fp(s.f, wrapL ? a : c, wrapL ? y + yb : y, 0); r.f.yaw = s.f.yaw + (wrapL ? -PI / 2 : PI / 2); quoins(w, r, 0, yb, 0, 0, 0, !wrapL, wrapL); on(w, s, 0, 0, 0); }\n    if (wrapL) { b.tint = ST; for')
R('y - d, y + yb, .020f, L); } };','y - d, y + .02f, .020f, L); } };')
R('{wrapR ? c + .025f : x1, y + yb, EAVE}','{wrapR ? c + .025f : x1, y + .02f, EAVE}')
# white sashes on the avenue
R('std::string n = dh ? std::string("fw_dh") + char(\'0\' + (tan ? 5 : sh)) : nm; w.put(n, p, s.f.yaw, hw, h / 2, dh ? SA : s.p < -.1f || s.f.yaw > .1f && s.f.yaw < 2 ? Tint{232, 234, 232} : PALE, 1, sd);','const bool ave = std::fabs(s.f.yaw - PI / 2) < .1f; std::string n = dh ? std::string("fw_dh") + char(\'0\' + (tan ? 5 : sh)) : nm; const Tint sa = ave ? Tint{206, 208, 206} : dh ? SA : PALE; w.put(ave ? ck::white(w, n) : n, p, s.f.yaw, hw, h / 2, sa, 1, sd);')
R('s.f.yaw, hw, h, u, .055f, SA)','s.f.yaw, hw, h, u, .055f, ave ? Tint{255, 255, 252} : SA)')
R('y - .01f, 13.58f);','y - .015f, 13.60f, ST, 1.13f);'); R('.20f, .22f, .20f, .09f, .055f, L)','.17f, .20f, .17f, .08f, .065f, L)')
open(p,'w').write(t)
