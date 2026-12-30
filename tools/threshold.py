#!/usr/bin/env python3
"""In and out of a house as one place: does the picture jump at the door?

    python3 tools/threshold.py walk OUTDIR [--houses butler low lerner] [--lights sun grey night] [--size 480 270] [--far 8] [--crowd]
    python3 tools/threshold.py measure OUTDIR [--worst 5]
    python3 tools/threshold.py strip OUTDIR HOUSE_LIGHT FILE.jpg [--other OUTDIR2] [--every 4] [--from M] [--to M]
    python3 tools/threshold.py film OUTDIR HOUSE_LIGHT FILE.mp4 [--other OUTDIR2]

walk: morningside --film walks at 1.4 m/s from 8 m before the door to 8 m behind it, turns round and walks back, 30 pictures a second, all with the processor
(xvfb-run) if there is no screen. A walk along the campus alone, without a door, is taken in every light as a measure ("campus").

measure, for every pair of pictures that follow one another:
  bright   change of the mean brightness of the picture, in per cent of it (numbers of the screen, luma). It should stay under 2.
  same     the same for things that stay in the picture, in steps of one per cent: by how much the picture before has to be made lighter so that most of it is found again in this one.
           A dark door frame that passes close by the eye changes bright; only light or the camera changes this.
  pop      something that appears, vanishes or jumps: every field of the picture (1/16 of its breadth) is looked for in the picture before, wherever it has moved to;
           what is left over, in hundredths of white, the mean of the ten worst fields, less what is usual in the four pictures before and after.
Turning round is reported by itself: there the picture changes because one looks elsewhere.
"""
import argparse, math, os, re, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIGHTS = {"sun": "at:1003-1330:fair", "grey": "at:1226-1330:overcast", "dusk": "at:1101-1745:fair", "night": "at:1205-2200:fair", "late": "at:1229-0200:fair"}
# which door of a house (the how manieth to the outside), and metres to the side of its middle: a walker with one leaf before him
DOOR = {"mudd": (2, 0.0), "lerner": (2, 0.0)}
DEEP = {"lerner": 4.2}      # metres behind the door at most: at 4.9 its screen hangs in the way, and the walk went into it
CAMPUS = (60, -108, 180)      # College Walk: where from, and which way


def gates(house):
    out = []
    for l in open(f"{ROOT}/assets/inside/{house}.plan"):
        q = l.split()
        if q[:3] == ["gate", "d", "-1"]:
            out.append(dict(at=tuple(map(float, q[4:7])), yaw=float(q[7]), w=float(q[8]), leaves=int(q[13])))
    return out


def script(house, light, far, crowd):
    name = f"{house}_{light}"
    if house == "campus":
        x, y, yaw = CAMPUS
        head, up, sx, sy = yaw, "", x, y
    else:
        k, side = DOOR.get(house, (0, 0.0))
        G = gates(house)[k]
        c, s = math.cos(G["yaw"]), math.sin(G["yaw"])
        to = lambda a, b: (G["at"][0] + a * c - b * s, G["at"][1] + a * s + b * c)
        sx, sy = to(side, -far)
        head, up = math.degrees(G["yaw"]) + 90, f" {G['at'][2] + .05:.3f}"
    L = [f"name {name}_turn", f"light {LIGHTS[light]}", "third 0", "feel 0", "near 0", f"at {sx:.3f} {sy:.3f} {head:.2f} 0{up}", f"crowd {int(crowd)}", "wait 0.6"]
    L += [f"name {name}_in", f"walk {far + min(far, DEEP.get(house, far))}"]
    if house != "campus":
        L += [f"name {name}_turn", "go 1 - 180", f"name {name}_out", f"walk {far + min(far, DEEP.get(house, far))}"]
    return L


def walk(a):
    """all walks in one start of the engine: building the campus takes longer than walking"""
    os.makedirs(a.dir, exist_ok=True)
    L = []
    for light in a.lights:
        for house in a.houses + ([] if a.no_campus else ["campus"]):
            L += script(house, light, a.far, a.crowd)
    open(f"{a.dir}/film.txt", "w").write("\n".join(L) + "\n")
    env = dict(os.environ)
    if a.quick:
        env["NOPICS"] = "1"
        a.more = ["--tex", "512"] + a.more
    if a.list_only:
        return
    cmd = [a.engine, "--film", f"{a.dir}/film.txt", a.dir, "--size", str(a.size[0]), str(a.size[1])] + a.more
    if not os.environ.get("DISPLAY") and sys.platform.startswith("linux"):
        cmd = ["xvfb-run", "-a"] + cmd
    print(" ".join(cmd), flush=True)
    with open(f"{a.dir}/log.txt", "w") as log:
        r = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=log)
    print("done" if not r.returncode else f"the engine ended with {r.returncode}, see {a.dir}/log.txt")
    return r.returncode


def told(d):
    out = []
    for l in open(f"{d}/told.txt"):
        q = l.split()
        out.append(dict(name=q[0], eye=tuple(map(float, q[1:4])), yaw=float(q[4]), **{q[k]: float(q[k + 1]) for k in range(5, len(q) - 1, 2)}))
    return out


def depth(house, e):
    """metres behind the outer face of the door"""
    if house == "campus":
        return CAMPUS[0] - e[0]
    G = gates(house)[DOOR.get(house, (0, 0))[0]]
    c, s = math.cos(G["yaw"]), math.sin(G["yaw"])
    return (e[1] - G["at"][1]) * c - (e[0] - G["at"][0]) * s


W, H, B, REACH = 192, 108, 12, 10      # size at which pictures are compared, breadth of a field, how far one looks for it in the picture before


def luma(path):
    im = np.asarray(Image.open(path).convert("RGB").resize((W, H), Image.BOX), np.float32) / 255
    return im @ np.array([.2126, .7152, .0722], np.float32)


def apart(a, b, reach, n):
    """how far every field (n points wide) of picture b is from the most alike place in picture a, whatever way it moved"""
    h, w = b.shape
    p = np.pad(a, reach, mode="edge")
    best = np.full((h // n, w // n), 9., np.float32)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            best = np.minimum(best, np.abs(b - p[reach + dy: reach + dy + h, reach + dx: reach + dx + w]).reshape(h // n, n, w // n, n).mean((1, 3)))
    return best


GAINS = np.exp(np.linspace(-.12, .12, 25))


def strange(a, b):
    """what is left over in every field of b, and by how much the light on what stays in the picture has changed (as a logarithm): the factor with which most of a can be found again in b"""
    half = lambda i: i.reshape(H // 2, 2, W // 2, 2).mean((1, 3))
    x, y = half(a), half(b)
    e = [np.sort(apart(np.minimum(x * g, 1), y, 5, 6).ravel())[: int(.7 * (H // B) * (W // B))].mean() for g in GAINS]
    g = GAINS[int(np.argmin(e))]
    return apart(np.minimum(a * g, 1), b, REACH, B), float(np.log(g))


LEG = re.compile(r"^(.*)_(in|out|turn)_\d+$")


def walks(d):
    """name of a walk -> its three legs, each a list of records"""
    out = {}
    for r in told(d):
        m = LEG.match(r["name"])
        if m and os.path.exists(f"{d}/{r['name']}.jpg"):
            out.setdefault(m[1], {}).setdefault(m[2], []).append(r)
    return out


def pair(ab):
    b, same = strange(*ab)
    return float(np.sort(b.ravel())[-10:].mean()) * 100, abs(same) * 100


def numbers(leg):
    I = [x[1] for x in leg]
    m = np.array([i.mean() for i in I])
    b = np.abs(np.diff(m)) / np.maximum((m[1:] + m[:-1]) / 2, 1e-4) * 100
    with ProcessPoolExecutor() as T:
        r, same = np.array(list(T.map(pair, zip(I[:-1], I[1:]), chunksize=16))).T
    pop = r - np.array([np.median(np.r_[r[max(0, k - 4): k], r[k + 1: k + 5]]) for k in range(len(r))])
    return m, b, same, np.maximum(pop, 0)


def measure(a):
    print(f"{'walk':<22}{'pictures':>9}{'mean':>12}{'bright: worst':>15}{'over 2 %':>10}{'99th':>7}{'same: worst':>13}{'99th':>7}{'pop: worst':>12}{'99th':>7}   where (m behind the face of the door)")
    d = a.dir
    for n, legs in walks(d).items():
        house = n.rsplit("_", 1)[0]
        for leg, rs in legs.items():
            if len(rs) < 6:
                continue
            with ThreadPoolExecutor(4) as T:
                x = list(zip(rs, T.map(lambda r: luma(f"{d}/{r['name']}.jpg"), rs)))
            m, b, s, p = numbers(x)
            at = lambda k: depth(house, x[k + 1][0]["eye"])
            B, Q, P = (np.argsort(-v)[: a.worst] for v in (b, s, p))
            print(f"{n + ' ' + leg:<22}{len(x):>9}{m.min() * 255:>7.0f}..{m.max() * 255:<3.0f}{b.max():>13.2f}{int((b > 2).sum()):>12}{np.percentile(b, 99):>7.2f}{s.max():>13.2f}{np.percentile(s, 99):>7.2f}{p.max():>12.2f}{np.percentile(p, 99):>7.2f}   "
                  + "bright " + ", ".join(f"{b[k]:.1f} at {at(k):+.2f}" for k in B) + "; same " + ", ".join(f"{s[k]:.1f} at {at(k):+.2f}" for k in Q) + "; pop " + ", ".join(f"{p[k]:.1f} at {at(k):+.2f}" for k in P))
            if a.csv:
                with open(f"{d}/{n}_{leg}.csv", "w") as o:
                    o.write("picture,depth,mean,bright,same,pop,lit,key,door\n")
                    for k in range(len(b)):
                        r = x[k + 1][0]
                        o.write(f"{r['name']},{at(k):.3f},{m[k + 1] * 255:.2f},{b[k]:.3f},{s[k]:.3f},{p[k]:.3f},{r['lit']},{r['key']},{r['door']}\n")


def pick(a, d):
    house = a.walk.rsplit("_", 1)[0]
    return [(r, depth(house, r["eye"])) for leg in walks(d)[a.walk].values() for r in leg]


def strip(a):
    dirs = [a.dir] + ([a.other] if a.other else [])
    rows = []
    for d in dirs:
        rows.append([(r, z) for r, z in pick(a, d) if f"_{a.leg}_" in r["name"] and a.first <= z <= a.last][:: a.every])
    n = max(map(len, rows))
    per = a.across
    w = a.width
    im0 = Image.open(f"{dirs[0]}/{rows[0][0][0]['name']}.jpg")
    h = round(w * im0.height / im0.width)
    lines = math.ceil(n / per)
    pad, cap = 4, 16
    out = Image.new("RGB", (per * (w + pad) + pad, lines * len(rows) * (h + cap + pad) + (lines - 1) * 10 + pad), (24, 24, 26))
    g = ImageDraw.Draw(out)
    for j, row in enumerate(rows):
        for k, (r, z) in enumerate(row):
            x = pad + (k % per) * (w + pad)
            y = pad + (k // per) * (len(rows) * (h + cap + pad) + 10) + j * (h + cap + pad)
            g.text((x + 2, y + 2), f"{['before', 'after'][j] + '  ' if a.other else ''}{z:+.2f} m", fill=(205, 205, 200))
            out.paste(Image.open(f"{dirs[j]}/{r['name']}.jpg").resize((w, h), Image.LANCZOS), (x, y + cap))
    os.makedirs(os.path.dirname(os.path.abspath(a.file)), exist_ok=True)
    out.save(a.file, quality=88)
    print(a.file, out.size)


def film(a):
    import tempfile
    dirs = [a.dir] + ([a.other] if a.other else [])
    os.makedirs(os.path.dirname(os.path.abspath(a.file)), exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        for j, d in enumerate(dirs):
            order = {r["name"]: k for k, r in enumerate(told(d))}
            with open(f"{t}/{j}.txt", "w") as o:
                for r in sorted((r for leg in walks(d)[a.walk].values() for r in leg), key=lambda r: order[r["name"]]):
                    o.write(f"file '{os.path.abspath(d)}/{r['name']}.jpg'\nduration {1 / 30:.6f}\n")
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for j in range(len(dirs)):
            cmd += ["-f", "concat", "-safe", "0", "-i", f"{t}/{j}.txt"]
        if len(dirs) > 1:
            cmd += ["-filter_complex", "hstack=inputs=2"]
        cmd += ["-r", "30", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.file]
        subprocess.run(cmd, check=True)
    print(a.file, f"{os.path.getsize(a.file) / 1e6:.1f} MB")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
s = p.add_subparsers(dest="what", required=True)
q = s.add_parser("walk")
q.add_argument("dir")
q.add_argument("--houses", nargs="*", default=["butler", "low", "lerner"])
q.add_argument("--lights", nargs="*", default=["sun", "grey", "night"], choices=list(LIGHTS))
q.add_argument("--size", nargs=2, type=int, default=[480, 270])
q.add_argument("--far", type=float, default=8)
q.add_argument("--crowd", action="store_true", help="with passers-by (they make noise in the numbers)")
q.add_argument("--quick", action="store_true", help="small pictures of the materials: for numbers, where the processor draws")
q.add_argument("--list-only", action="store_true", help="only write DIR/film.txt, for an engine that is open already (--film - reads its list as it comes; a line into DIR before it)")
q.add_argument("--no-campus", action="store_true")
q.add_argument("--engine", default=f"{ROOT}/build/morningside")
q.add_argument("--more", nargs=argparse.REMAINDER, default=[], help="whatever else the engine is told, last")
q = s.add_parser("measure")
q.add_argument("dir")
q.add_argument("--worst", type=int, default=3)
q.add_argument("--csv", action="store_true")
q = s.add_parser("strip")
q.add_argument("dir"), q.add_argument("walk"), q.add_argument("file")
q.add_argument("--other"), q.add_argument("--every", type=int, default=4), q.add_argument("--leg", default="in")
q.add_argument("--from", dest="first", type=float, default=-3), q.add_argument("--to", dest="last", type=float, default=3)
q.add_argument("--across", type=int, default=8), q.add_argument("--width", type=int, default=320)
q = s.add_parser("film")
q.add_argument("dir"), q.add_argument("walk"), q.add_argument("file")
q.add_argument("--other"), q.add_argument("--crf", type=int, default=24)
a = p.parse_args()
sys.exit({"walk": walk, "measure": measure, "strip": strip, "film": film}[a.what](a))
