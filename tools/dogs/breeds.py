"""Four dogs. Heights at the withers and proportions after the breed standards (Labrador 55 to 62 cm, German shepherd 55 to 65 cm and a tenth longer than high, Cairn terrier 24 to 33 cm; mixes of poodle and retriever 40 to 55 cm)."""
import numpy as np
from shape import Part, Dog, V, B, noise, smooth
def make(name, H=.57, body=1., chest=1., wide=1., leg=1., neck=1., nup=0., head=1., muz=1., muzw=1., skull=1., stop=1., ear="hang", tail="otter", slope=0., bone=1., furs=None, step=.005, lumps=None, beard=0., brow=0., tuck=1., fit=0.):
    """all lengths are of a dog of .57 m, then made as large as H. furs: length of the hair in metres (of that dog): body, back, neck, breast, belly, legs, breeches, head, face, ear, tail"""
    f = dict(body=.011, back=.011, neck=.014, breast=.016, belly=.013, legs=.007, breech=.016, head=.006, face=.003, ear=.006, tail=.012, feet=.004); f.update(furs or {}); P = []; add = lambda *a, **k: P.append(Part(*a, **k))
    C, L, D = (1, 0, 0), (0, 1, 0), (0, 0, 1)      # coat, light parts, dark parts
    S = (body - 1) * .55; hx = -S      # how much further back the hindquarters stand
    lg = (leg - 1) * .30; Z = lambda z: z + lg if z > .30 else z * (1 + lg / .30); z = lambda x, h: Z(h) - slope * max(0., .15 - x)
    c, w = chest, wide
    # trunk
    add("CHE", (.095, 0, z(.095, .432)), r=(.185, .098 * w, .142 * c), rot=(4, 0, 0), k=.03, fur=f["body"], flow=(-1, 0, -.30), mix=C)
    add("CHE", (.208, 0, z(.2, .412)), r=(.074, .080 * w, .100 * c), rot=(-16, 0, 0), k=.07, fur=f["breast"], flow=(-.25, 0, -1), mix=L)
    add("CHE", (.12, 0, z(.12, .315 - .03 * (c - 1))), r=(.12, .050 * w, .034), k=.04, fur=f["belly"], flow=(-1, 0, -.25), mix=L)
    add("CHE", (.155, 0, z(.155, .515)), (-.02, 0, z(-.02, .498)), .055, .058, k=.05, flat=.95, fur=f["back"], flow=(-1, 0, -.06), mix=D)
    add("LOIN", (-.09 + hx * .5, 0, z(-.09 + hx * .5, .452)), r=(.165 + S * .5, .082 * w, .100 * (.5 + .5 * c)), rot=(5 * tuck, 0, 0), k=.05, fur=f["body"], flow=(-1, 0, -.22), mix=C)
    add("LOIN", (.02 + hx * .3, 0, z(0, .513)), (-.20 + hx, 0, z(-.20 + hx, .508)), .045, .050, k=.05, fur=f["back"], flow=(-1, 0, -.04), mix=D)
    add("PEL", (-.245 + hx, 0, z(-.245 + hx, .462)), r=(.090, .080 * w, .092), rot=(-14, 0, 0), k=.05, fur=f["body"], flow=(-1, 0, -.45), mix=C)
    if fit:      # under a short coat one sees what lies below: blade and upper arm, the hollow behind them, breast bone, the big muscles of the thigh
        m = lambda bn, a, b, ra, rb, fl, flow, mix=C, k=.018: add(bn, a, b, ra, rb, k=k, side=bn not in ("CHE", "LOIN"), flat=fl, fur=f["body"], flow=flow, mix=mix)
        m("SCA", (.085, .056 * w, z(.08, .515)), (.180, .073 * w, z(.18, .425)), .026, .034, .62, (-.6, 0, -1)); m("HUM", (.075, .066 * w, z(.08, .425)), (.112, .083 * w, z(.11, .335)), .042, .026, .60, (-.6, 0, -1)); m("HUM", (.195, .066 * w, z(.2, .405)), (.135, .086 * w, z(.13, .325)), .030, .024, .66, (-.5, 0, -1))
        add("CHE", (.262, 0, z(.25, .405)), r=(.026, .030, .040), k=.03, fur=f["breast"], flow=(-.2, 0, -1), mix=L); m("CHE", (.235, .030, z(.23, .37)), (.170, .040, z(.17, .315)), .032, .026, .9, (-.3, 0, -1), L, .02)
        m("FEM", (-.195 + hx, .056 * w, z(-.2 + hx, .455)), (-.150 + hx, .078 * w, z(-.15 + hx, .335)), .042, .030, .55, (-.35, 0, -1)); m("FEM", (-.285 + hx, .052 * w, z(-.28 + hx, .440)), (-.250 + hx, .074 * w, z(-.25 + hx, .290)), .046, .030, .58, (-.6, 0, -1)); m("LOIN", (-.120 + hx, .062 * w, z(-.12 + hx, .400)), (-.135 + hx, .070 * w, z(-.13 + hx, .325)), .020, .012, .5, (-.8, 0, -.6))
    # neck and head; nup: the neck is carried steeper
    n0, n1 = V(.175, 0, z(.17, .478)), None; a = np.radians(50 + nup); ln = .195 * neck; n1 = n0 + V(np.cos(a), 0, np.sin(a)) * ln; nm = (n0 + n1) / 2; r0, r1 = .086 * (.4 + .6 * neck ** -.3) * w ** .5, .060 * (skull * .5 + .5)
    add("NECK1", tuple(n0), tuple(nm), r0, (r0 + r1) / 2, k=.05, flat=.88, fur=f["neck"], flow=(-.5, 0, -1), mix=C); add("NECK2", tuple(nm), tuple(n1), (r0 + r1) / 2, r1, k=.03, flat=.90, fur=f["neck"], flow=(-.6, 0, -1), mix=C)
    add("NECK1", tuple(n0 + V(-.05, 0, .035)), tuple(nm + V(-.03, 0, .035)), .040, .036, k=.05, fur=f["neck"], flow=(-1, 0, -.5), mix=D)
    o = n1 + V(.038, 0, .030); h = head; q = lambda x, y, zz: tuple(o + V(x, y, zz) * h); s_, mz = skull, muz      # the head round the middle of the skull
    add("HEAD", q(0, 0, 0), r=np.array((.066, .057 * s_, .052 * (.6 + .4 * s_))) * h, k=.022 * h, fur=f["head"], flow=(-1, 0, .1), mix=C)
    add("HEAD", q(-.045, 0, -.008), r=np.array((.040, .042 * s_, .045)) * h, k=.03 * h, fur=f["head"], flow=(-1, 0, -.4), mix=C)
    add("HEAD", q(.008, .034 * s_, -.026), r=np.array((.046, .026, .034)) * h, k=.02 * h, side=False, fur=f["head"], flow=(-1, 0, -.4), mix=(.8, .2, 0))      # cheeks
    add("HEAD", q(.040, .021 * s_, .024), r=np.array((.022, .020, .017 * stop)) * h, k=.016 * h, fur=f["head"] + brow, flow=(.4, .3, .8) if brow else (-1, 0, .3), mix=C)      # brows
    m0, m1 = .046, .046 + .098 * mz
    add("HEAD", q(m0, .010, -.022), q(m1, .009, -.027), .031 * h * muzw, .0245 * h * muzw, k=.016 * h, fur=f["face"] + beard * .5, flow=(-1, .2, -.35), mix=(.25, .35, .40))      # upper jaw, two sides of one bridge
    add("HEAD", q(m0 - .004, 0, -.004), q(m1 + .004, 0, -.015), .016 * h, .0125 * h, k=.014 * h, fur=f["face"], flow=(-1, 0, .1), mix=(.4, .1, .5))
    add("HEAD", q(m0 + .02, .017, -.040), q(m1 - .012, .012, -.043), .017 * h * muzw, .016 * h * muzw, k=.008 * h, fur=f["face"] + beard, flow=(-.5, .2, -1), mix=(.1, .5, .4))      # the lips hang over
    add("JAW", q(-.005, .012, -.052), q(m1 - .016, .006, -.057), .020 * h, .0125 * h * muzw, k=.006 * h, fur=f["face"] + beard * 1.3, flow=(-.6, 0, -1), mix=(.1, .7, .2))
    nose = V(*q(m1 + .016, 0, -.012)); add("HEAD", tuple(nose), r=np.array((.0125, .0172, .0135)) * h, k=.004 * h, fur=0, mix=D, kind=1)
    eye = V(*q(.050, .036 * s_, .006))      # found again on the skin below
    J = dict(size=H / .57, nose=nose, eye=eye, eyer=.0112 * h, NECK1=n0, NECK2=nm, HEAD=n1 + V(.01, 0, .01), JAW=V(*q(-.005, 0, -.040)), mouth=V(*q(m1 + .006, 0, -.052)), corner=V(*q(.040, 0, -.050)), hscale=h)
    e0 = V(*q(-.012, .046 * s_, .030)); J["EARL"] = e0
    if ear == "hang":
        add("EAR", q(-.010, .052 * s_, .022), r=np.array((.026, .008, .020)) * h, rot=(0, 28, 0), k=.010 * h, side=True, fur=f["ear"], flow=(.1, .1, -1), mix=(.8, 0, .2)); add("EAR", q(-.002, .0660 * s_, -.020), r=np.array((.033, .0062, .049)) * h, rot=(-16, 9, 0), k=.010 * h, side=True, fur=f["ear"], flow=(.1, 0, -1), mix=(.8, 0, .2))
    elif ear == "long":
        add("EAR", q(-.012, .052 * s_, .018), r=np.array((.026, .010, .022)) * h, rot=(0, 24, 0), k=.012 * h, side=True, fur=f["ear"], flow=(.1, .1, -1), mix=(.8, 0, .2)); add("EAR", q(-.006, .066 * s_, -.030), r=np.array((.032, .012, .058)) * h, rot=(-4, 5, 0), k=.012 * h, side=True, fur=f["ear"], flow=(.1, 0, -1), mix=(.8, 0, .2))
    elif ear == "fold":
        add("EAR", q(-.016, .040 * s_, .048), r=np.array((.020, .006, .024)) * h, rot=(8, -20, 30), k=.010 * h, side=True, fur=f["ear"], flow=(.2, .1, 1), mix=(.6, 0, .4)); add("EAR", q(.010, .053 * s_, .052), r=np.array((.024, .0055, .017)) * h, rot=(-35, 24, -20), k=.006 * h, side=True, fur=f["ear"], flow=(.8, .4, -.4), mix=(.5, 0, .5))
    else:      # up: two cones side by side, hollow before
        t = .118 if ear == "up" else .070; ew = .036 if ear == "up" else .024
        add("EAR", q(-.024, .036 * s_, .030), q(-.020, .052 * s_, .030 + t * .78), ew * h, .0065 * h, k=.010 * h, side=True, fur=f["ear"], flow=(0, 0, 1), mix=C); add("EAR", q(-.024 + ew * 1.05, .034 * s_ + ew * .62, .046), q(-.004, .062 * s_, .032 + t * .86), ew * .92 * h, .010 * h, k=-1, off=True)
        add("EAR", q(-.020, .034 * s_, .034), q(-.018, .050 * s_, .034 + t * .80), ew * h, .0060 * h, k=.010 * h, side=True, fur=f["ear"], flow=(0, 0, 1), mix=(.35, .15, .5)); add("EAR", q(-.020 + ew * .80, .036 * s_ + ew * .34, .058), q(-.006, .056 * s_, .034 + t * .78), ew * .72 * h, .0050 * h, k=-1, off=True)
    # fore leg
    el, wr, pa = V(.120, .080 * w, z(.12, .300)), V(.148, .076 * w, .118 * leg), V(.170, .077 * w, .036); sh = V(.212, .056 * w, z(.22, .395)); sc = V(.105, .040, z(.1, .530)); b = bone
    add("SCA", tuple(sc), tuple(sh), .032, .038, k=.05, side=True, flat=.8, fur=f["body"], flow=(-.6, 0, -1), mix=C); add("HUM", tuple(sh), tuple(el + V(0, 0, .015)), .038, .043, k=.05, side=True, flat=.85, fur=f["body"], flow=(-.5, 0, -1), mix=C); add("HUM", tuple(sc + V(-.01, .022, -.11)), tuple(el + V(-.022, 0, .02)), .050, .030, k=.03, side=True, flat=.7, fur=f["body"], flow=(-.6, 0, -1), mix=C)
    add("RAD", tuple(el), tuple((el + wr) / 2), .035 * b ** .5, .0245 * b, k=.03, side=True, flat=.85, fur=f["legs"], flow=(-.25, 0, -1), mix=L); add("RAD", tuple((el + wr) / 2), tuple(wr), .0245 * b, .0200 * b, k=.003, side=True, flat=.95, fur=f["legs"], flow=(-.25, 0, -1), mix=L); add("RAD", tuple(el + V(-.028, 0, .012)), tuple(el + V(-.006, 0, -.02)), .016, .018, k=.02, side=True, fur=f["legs"], flow=(-.5, 0, -1), mix=L)
    add("RAD", tuple(wr + V(.004, 0, .004)), r=(.0218 * b, .0212 * b, .026), k=.006, side=True, fur=f["legs"], flow=(-.2, 0, -1), mix=L); add("MC", tuple(wr), tuple(pa), .0192 * b, .0200 * b, k=.004, side=True, fur=f["legs"], flow=(-.1, 0, -1), mix=L)
    def paw(bn, m, x, y, k):      # four toes, the middle ones ahead; claws
        add(bn, (x + .010, y, .023), r=(.036 * k, .0275 * k, .0205 * k), k=.012, side=True, fur=f["feet"], flow=(1, 0, -.4), mix=L)
        for dy, dx in ((-.0205, .017), (-.0072, .030), (.0078, .030), (.0212, .015)): add(bn, (x + (dx - .012) * k, y + dy * .85 * k, .021 * k), (x + (dx + .003) * k, y + dy * k, .0125 * k), .0118 * k, .0105 * k, k=.0035, side=True, fur=f["feet"], flow=(1, 0, -.4), mix=L); add(bn, (x + (dx + .013) * k, y + dy * 1.02 * k, .0115 * k), (x + (dx + .022) * k, y + dy * 1.04 * k, .0045 * k), .0038 * k, .0018 * k, k=.001, side=True, fur=0, mix=D, kind=1)
    paw("PAW", 0, .183, .077 * w, b ** .5)
    # hind leg
    hp, kn, hk, tp = V(-.238 + hx, .050, z(-.238 + hx, .468)), V(-.165 + hx, .082 * w, z(-.165 + hx, .308) if leg >= 1 else .308 * (.4 + .6 * leg)), V(-.325 + hx, .076 * w, .152 * leg), V(-.300 + hx, .077 * w, .036)
    add("FEM", tuple(hp), tuple(kn + V(-.012, 0, .012)), .080, .036, k=.04, side=True, flat=.70, fur=f["body"], flow=(-.45, 0, -1), mix=C); add("FEM", tuple(hp + V(-.045, .008, -.04)), tuple((kn + hk) / 2 + V(-.012, 0, .038)), .056, .030, k=.03, side=True, flat=.68, fur=f["breech"], flow=(-.7, 0, -1), mix=(.6, .4, 0)); add("FEM", tuple(kn + V(.006, 0, .004)), r=(.026, .018, .040), k=.03, side=True, fur=f["body"], flow=(-.3, 0, -1), mix=C)
    add("TIB", tuple(kn + V(-.012, 0, 0)), tuple((kn + hk * 1.2) / 2.2), .042, .027 * b ** .5, k=.012, side=True, flat=.8, fur=f["legs"], flow=(-.7, 0, -1), mix=(.4, .6, 0)); add("TIB", tuple((kn + hk) / 2), tuple(hk), .0265 * b ** .5, .0185 * b, k=.004, side=True, flat=.85, fur=f["legs"], flow=(-.7, 0, -1), mix=L); add("MT", tuple(hk + V(-.007, 0, .010)), tuple(hk + V(-.002, 0, -.01)), .0135 * b, .0155 * b, k=.014, side=True, fur=f["legs"], flow=(-.2, 0, -1), mix=L); add("TIB", tuple(hk + V(-.004, 0, .045)), tuple(hk + V(-.009, 0, .012)), .0105, .0125, k=.022, side=True, fur=f["legs"], flow=(0, 0, -1), mix=L)
    add("MT", tuple(hk), tuple(tp), .0188 * b, .0190 * b, k=.004, side=True, fur=f["legs"], flow=(.1, 0, -1), mix=L); paw("TOE", 0, -.288 + hx, .077 * w, b ** .5 * .95)
    # tail, straight in this pose; five bones
    t0 = V(-.315 + hx, 0, z(-.315 + hx, .505)); T = dict(otter=(.35, .034, .010, -30), sabre=(.42, .026, .010, -48), plume=(.30, .020, .009, 25), stump=(.17, .018, .006, 70))[tail]; d = V(-np.cos(np.radians(T[3])), 0, np.sin(np.radians(T[3])))
    for k in range(5):
        u0, u1 = k / 5, (k + 1) / 5; r = lambda u: T[1] * (1 - u) + T[2] * u; fl = f["tail"] * (1 if k < 4 else .8) * (.55 if k == 0 else 1); down = (0, 0, -.55) if tail in ("sabre", "plume") else (0, 0, 0)
        add("T%d" % (k + 1), tuple(t0 + d * T[0] * u0 + (V(.03, 0, 0) if k == 0 else 0)), tuple(t0 + d * T[0] * u1), r(u0), r(u1), k=.03 if k == 0 else .0005, fur=fl, flow=tuple(d + V(*down)), mix=(.7, .3, 0) if k > 2 else (.6, 0, .4)); J["T%d" % (k + 1)] = t0 + d * T[0] * u0
    D_ = None; J.update(PEL=V(-.235 + hx, 0, z(-.235 + hx, .485)), LOIN=V(-.10 + hx * .5, 0, z(-.1 + hx * .5, .490)), CHE=V(.045, 0, z(.045, .480)), SCAL=sc, HUML=sh, RADL=el, MCL=wr, PAWL=pa, FEML=hp, TIBL=kn, MTL=hk, TOEL=tp, tail_end=t0 + d * T[0], hollar=nm * .35 + n1 * .65, collr=(r0 + r1) / 2 * .35 + r1 * .72, cold=unit_(n1 - n0), withers=z(.12, .57))
    # at the size it has
    K = H / .57
    for p in P:
        p.a = p.a * K; p.ra *= K; p.rb *= K; p.k *= K if p.k > 0 else 1; p.fur *= K
        if p.b is not None: p.b = p.b * K
        if p.r is not None: p.r = p.r * K
    for n in list(J):
        if n not in ("size", "cold", "hscale"): J[n] = J[n] * K
    dog = Dog(name, P, J, step * K, lumps); dog.dress = dressed(name); J["size"] = K
    def onto(o, d, deep):      # from outside at o + d inwards to the skin
        t = np.linspace(.05, -.03, 400) * K * head; p = o + unit_(d) * t[:, None]; g = dog.dist(p); i = int(np.argmax(g < 0)); return p[i] - unit_(d) * deep
    J["eye"] = onto(J["eye"], V(.62, .72, .18), J["eyer"] * .50); P.append(Part("HEAD", tuple(J["eye"] + V(.62, .72, .10) * J["eyer"] * 1.05), r=V(.62, .74, .62) * J["eyer"], rot=(0, 0, 40), k=-1, off=True)); return dog
def dressed(name):
    """what the pieces alone do not say: short hair round eyes and nose, and which places are light or dark"""
    def f(D, c):
        K = D.j["size"]; p = c["p"] * np.array([1, 0, 1]) + np.abs(c["p"]) * np.array([0, 1, 0]); h = D.j["hscale"] * K; e = np.linalg.norm(p - D.j["eye"], axis=1); no = np.linalg.norm(p - D.j["nose"], axis=1); hair = c["fur"] * (.04 + .96 * smooth(1.05, 4.2, e / D.j["eyer"])) * (.05 + .95 * smooth(.014 * h, .042 * h, no)); m = c["mix"]; x, y, z = (p / K).T; hd = ((p - D.j["HEAD"]) / h).T; n = noise(p / K, 14, 0) * .5 + noise(p / K, 45, 2) * .3; onhead = smooth(-.02, .03, (p - D.j["NECK2"]) @ D.j["cold"] / h - .06)
        face = onhead * smooth(.055, .115, hd[0] + n * .008); rim = 1 - smooth(1.05, 1.42, e / D.j["eyer"] + n * .15); ear = c["bones"][:, B["EARL"]] + c["bones"][:, B["EARR"]]; W = c["bones"]; tail = W[:, B["T1"]:B["T5"] + 1].sum(1); end = W[:, B["T4"]] + W[:, B["T5"]]; leg = sum(W[:, B[q + s]] for q in ("RAD", "MC", "PAW", "TIB", "MT", "TOE") for s in "LR")
        light, dark = np.zeros(len(p)), np.zeros(len(p))
        if name == "shepherd":
            side = smooth(.325, .515, z + n * .05 + .06 * smooth(.02, .22, x)); dark = side * smooth(.275, .085, x + n * .05) * (1 - leg) * (1 - onhead) * (1 - .85 * smooth(-.24, -.40, x) * (1 - tail)); dark = np.maximum(dark, .45 * smooth(.45, .56, z - .9 * np.maximum(x - .12, 0)) * smooth(.36, .20, x) * (1 - onhead)); dark = np.maximum(dark, tail * (.45 + .4 * smooth(.0, -.5, c["n"][:, 2] * -1)) + .5 * end); dark = np.maximum(dark, smooth(.030, .125, onhead * hd[0] + n * .012 - .010 * smooth(.02, .06, hd[2] - .04))); dark = np.maximum(dark, .8 * ear * smooth(-.2, .5, -c["n"][:, 0])); dark = np.maximum(dark, .35 * smooth(.02, .05, hd[2] - .045) * onhead); light = np.clip(leg * .9 + smooth(.40, .30, z) * (1 - leg) * .7 + .4 * onhead * smooth(.02, -.03, hd[2]), 0, 1)
        elif name == "labrador": light = np.clip(.55 * smooth(.36, .24, z) + .30 * leg + .4 * smooth(-.27, -.33, x) * (1 - tail) + .5 * (1 - np.abs(c["n"][:, 2])) * tail + .30 * face, 0, 1) * (1 - ear); dark = np.clip(.75 * ear + .45 * smooth(.50, .56, z + n * .02) * (1 - onhead), 0, 1)
        elif name == "terrier": dark = np.clip(ear * .9 + .75 * face * smooth(.10, .13, hd[0]) + .5 * smooth(.42, .54, z + n * .05) * (1 - onhead) + .5 * end, 0, 1); light = np.clip(.8 * smooth(.32, .22, z) + .5 * onhead * smooth(.05, .02, np.abs(hd[0] - .04)), 0, 1)
        else: light = np.clip(.6 * smooth(.30, .15, z) + .6 * face + .5 * end, 0, 1); dark = np.clip(.8 * ear + .35 * smooth(.48, .55, z) * (1 - onhead), 0, 1)
        dark = np.maximum(dark, .85 * onhead * smooth(.004, .0015, np.abs(hd[2] + .0275 + .10 * np.maximum(0, .085 - hd[0]))) * smooth(.060, .075, hd[0]) * smooth(.17, .15, hd[0])); dark = np.maximum(dark, rim); light = light * (1 - dark); seams(name, c, x, y, z, onhead, leg); return hair, np.stack([1 - light - dark, light, dark], -1).clip(0, 1), rim * (1 - (c["kind"] > 0))
    return f
SEAMS = (((.150, .560), (.262, .400), 1., .7), ((.052, .515), (.066, .335), -.7, .5), ((-.300, .470), (-.262, .285), 1., .8), ((-.150, .455), (-.118, .345), -.6, .5), ((.215, .345), (.150, .300), .8, .4))      # neck, behind the shoulder, back of the thigh, flank, breast: from, to; hairs meet (+) or part (-); how much
def seams(name, c, x, y, z, onhead, leg):
    """where the coat turns: hairs run against each other in a crest, or part, and one sees between them"""
    c["ridge"] = np.zeros(len(x))
    if name not in ("labrador", "shepherd"): return
    for a, b, way, much in SEAMS:
        a, b = np.array(a), np.array(b); d = b - a; l = np.hypot(*d); d = d / l; m = np.array([-d[1], d[0]]); t = ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / l; w = .010 * noise(c["p"] / c["size"], 26, 3); s = (x - a[0]) * m[0] + (z - a[1]) * m[1] + w; on = smooth(-.08, .12, t) * smooth(1.08, .88, t) * smooth(.018, .040, y) * (1 - onhead) * (1 - leg) * much
        turn = -way * np.sign(s) * np.exp(-np.abs(s) / .026) * on * smooth(0, .004, np.abs(s)); c["flow"][:, 0] += m[0] * turn * 1.3; c["flow"][:, 2] += m[1] * turn * 1.3; c["ridge"] = np.maximum(c["ridge"], np.exp(-(s / .009) ** 2) * on)
    f = c["flow"]; f -= c["n"] * (f * c["n"]).sum(-1, keepdims=True); c["flow"] = unit_n(f)
unit_n = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def skinfold(K, neck, throat):
    """loose skin: soft folds across the throat and down the side of the neck, dimples behind the elbow; and a coat never lies as even as paint"""
    def f(p, q):
        x, y, z = np.moveaxis(q / K, -1, 0); on = smooth(.12, .20, x) * smooth(.40, .46, z) * smooth(.36, .30, x); u = (x * .77 - z * .64); fold = np.sin((u + .010 * noise(q / K, 16, 5)) * 6.283 / .034) * .5 + .5; front = smooth(-.24, -.10, u)
        e = np.exp(-(((x - .085) / .03) ** 2 + ((z - .32) / .035) ** 2)); return K * ((neck + throat * front) * on * fold ** 1.6 + .0016 * (noise(q / K, 20, 6) + .6 * noise(q / K, 41, 7)) * smooth(.12, .22, z) * smooth(.40, .30, x) + .0022 * e * np.sin((x + z) * 6.283 / .022))
    return f
unit_ = lambda v: v / np.linalg.norm(v)
def curls(a, f, far=.0): return lambda p, q: a * (noise(q, f) * .7 + noise(q, f * 2.1, 1) * .35) * smooth(.03, .09, q[..., 2]) * (1 - .65 * smooth(.14, .20, q[..., 0]))
BREEDS = dict(
    labrador=lambda: make("labrador", .575, bone=1.20, chest=1.12, wide=1.13, head=1.10, muz=.90, muzw=1.14, skull=1.08, leg=.93, neck=.92, tuck=.7, fit=1., lumps=skinfold(1.01, .0016, .0034)),
    shepherd=lambda: make("shepherd", .62, body=1.12, chest=.98, wide=.90, neck=1.05, nup=4, head=1.02, muz=1.04, muzw=.96, skull=.96, stop=1.05, ear="up", tail="sabre", slope=.07, bone=.95, fit=1., lumps=skinfold(1.09, .0010, .0010), furs=dict(body=.020, back=.022, neck=.036, breast=.034, belly=.026, legs=.008, breech=.040, head=.007, face=.003, ear=.006, tail=.042)),
    terrier=lambda: make("terrier", .30, body=1.20, chest=1.05, wide=1.20, leg=.72, neck=.92, nup=10, head=1.38, muz=.72, muzw=1.05, skull=1.05, stop=1.1, ear="prick", tail="stump", bone=1.35, tuck=.3, beard=.030, brow=.022, furs=dict(body=.052, back=.045, neck=.055, breast=.060, belly=.070, legs=.042, breech=.060, head=.034, face=.014, ear=.012, tail=.050, feet=.022), step=.0058, lumps=curls(.003, 60)),
    doodle=lambda: make("doodle", .47, body=1.02, chest=.98, wide=1.0, leg=1.06, neck=1.0, nup=14, head=1.10, muz=.84, muzw=1.12, skull=1.08, stop=1.2, ear="long", tail="plume", bone=1.25, beard=.022, brow=.014, furs=dict(body=.044, back=.042, neck=.048, breast=.050, belly=.050, legs=.040, breech=.046, head=.040, face=.018, ear=.050, tail=.075, feet=.022), step=.0055, lumps=curls(.0055, 48)))
