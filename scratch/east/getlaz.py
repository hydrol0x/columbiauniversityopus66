import requests,struct,zlib,os,time
CACHE='/tmp/claude-0/s/948675706019/scratchpad/east'
TILES=['995230']
T0=time.time()
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
def say(*a): print(*a,flush=True)
LAZURL = "https://data.cityofnewyork.us/api/views/7sc8-jtbz/files/dfe8b336-0307-4235-b00e-2742d8ac552a?filename=TopoBathymetric_Classified_LAZ.zip"
def rng(a, b):
    for k in range(5):
        r = S.get(LAZURL, headers={"Range": f"bytes={a}-{b}", "Accept-Encoding": "identity"}, timeout=120)
        if r.status_code == 206: return r.content, int(r.headers["Content-Range"].split("/")[1])
        time.sleep(3 + 3 * k)
    raise SystemExit(f"lidar range read: HTTP {r.status_code}")
def lidar_tiles():
    need = [t for t in TILES if not os.path.exists(f"{CACHE}/laz/{t}.laz")]
    if not need: return
    _, n = rng(0, 9); t, _ = rng(n - 70000, n - 1); i = t.rfind(b"PK\x05\x06"); sz, off = struct.unpack("<II", t[i + 12:i + 20]); j = t.rfind(b"PK\x06\x06")
    if j >= 0: sz, off = struct.unpack("<QQ", t[j + 40:j + 56])
    cd, _ = rng(off, off + sz - 1); p = 0; L = {}
    while cd[p:p + 4] == b"PK\x01\x02":
        m, = struct.unpack("<H", cd[p + 10:p + 12]); c, u = struct.unpack("<II", cd[p + 20:p + 28]); nl, el, cl = struct.unpack("<HHH", cd[p + 28:p + 34]); lo, = struct.unpack("<I", cd[p + 42:p + 46]); ex = cd[p + 46 + nl:p + 46 + nl + el]; q = 0
        while q + 4 <= len(ex):
            h, l = struct.unpack("<HH", ex[q:q + 4])
            if h == 1:
                v = list(struct.unpack(f"<{l // 8}Q", ex[q + 4:q + 4 + l // 8 * 8]))
                if u == 0xffffffff: u = v.pop(0)
                if c == 0xffffffff: c = v.pop(0)
                if lo == 0xffffffff: lo = v.pop(0)
            q += 4 + l
        L[cd[p + 46:p + 46 + nl].decode().split("/")[-1][:-4]] = (m, c, lo); p += 46 + nl + el + cl
    for nm in need:
        m, c, lo = L[nm]; h, _ = rng(lo, lo + 29); nl, el = struct.unpack("<HH", h[26:30]); a = st = lo + 30 + nl + el; d = zlib.decompressobj(-15) if m == 8 else None
        with open(f"{CACHE}/laz/{nm}.part", "wb") as f:
            while a < st + c:
                b = min(st + c, a + (8 << 20)) - 1; x, _ = rng(a, b); f.write(d.decompress(x) if d else x); a = b + 1
        os.rename(f"{CACHE}/laz/{nm}.part", f"{CACHE}/laz/{nm}.laz"); say("fetched lidar", nm)
lidar_tiles()
