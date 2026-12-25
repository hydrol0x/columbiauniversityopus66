#!/usr/bin/env python3
"""Reference photographs from Wikimedia Commons, for looking at only (never copied into assets).

  fetch_refs.py OUTDIR "search words" [count] [width]      full-text search, e.g. "Butler Library Columbia"
  fetch_refs.py OUTDIR "Category:Butler Library" [count] [width]
  fetch_refs.py OUTDIR "Subcats:Columbia University"        lists the sub-categories, to find the right names
Saves NN.jpg plus a contact sheet (sheet.jpg) and index.txt with titles, dates and licences."""
import sys, os, json, time, fcntl, urllib.parse, urllib.request, urllib.error, numpy as np, cv2
UA = {"User-Agent": "campus-recreation/1.0"}
LOCK = os.environ.get("REFS_LOCK", "/tmp/fetch_refs.lock")           # one polite queue per service for everybody on this machine: questions 20 s apart, pictures 1.5 s
def get(u):
    api = "api.php" in u
    for k in range(8):
        with open(LOCK + (".api" if api else ""), "a+") as l:
            fcntl.flock(l, fcntl.LOCK_EX); l.seek(0); t = l.read().strip(); time.sleep(max(0, min(600, float(t or 0) - time.time()))); wait = 20 if api else 1.5
            try: r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read(); return r
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504): print("failed", e.code, u[:90]); return b""
                wait = float(e.headers.get("retry-after") or 5) + (75 + 60 * k if api else 5 * (k + 1))
            except Exception as e: print("retry", str(e)[:80])
            finally: l.seek(0); l.truncate(); l.write(str(time.time() + wait))
    return b""
def main():
    out, q = sys.argv[1], sys.argv[2]; subs = q.startswith("Subcats:"); n = int(sys.argv[3]) if len(sys.argv) > 3 else 20; wd = int(sys.argv[4]) if len(sys.argv) > 4 else 1280; os.makedirs(out, exist_ok=True)
    if subs: r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", list="categorymembers", cmtitle="Category:" + q[8:], cmtype="subcat", cmlimit=200))) or b"{}"); print("\n".join(c["title"] for c in r.get("query", {}).get("categorymembers", []))); return
    p = dict(action="query", format="json", prop="imageinfo", iiprop="url|extmetadata|size|mime")
    p.update(dict(generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=n) if q.startswith("Category:") else dict(generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=n))
    
    for k in range(3):
        r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)) or b"{}")
        if "error" not in r: break
        print(r["error"].get("info", "")[:90], "(searching is often refused; Category: names work better)"); time.sleep(6)
    pages = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda a: a.get("index", 0)); T = []; log = open(f"{out}/index.txt", "a"); k0 = len([f for f in os.listdir(out) if f[:2].isdigit()])
    for pg in pages:
        i = (pg.get("imageinfo") or [{}])[0]
        if i.get("mime") not in ("image/jpeg", "image/png"): continue
        if i.get("size", 0) > 14e6: continue
        b = get(i["url"]); im = cv2.imdecode(np.frombuffer(b, np.uint8), 1) if b else None
        if im is None: continue
        if im.shape[1] > wd: im = cv2.resize(im, (wd, im.shape[0] * wd // im.shape[1]), interpolation=cv2.INTER_AREA)
        f = f"{k0 + len(T):02d}.jpg"; cv2.imwrite(f"{out}/{f}", im); m = i.get("extmetadata", {}); log.write(f"{f}  {pg['title']}  {m.get('DateTimeOriginal', {}).get('value', '')[:10]}  {m.get('LicenseShortName', {}).get('value', '')}\n")
        h, w = im.shape[:2]; s = min(320 / w, 240 / h); t = np.zeros((262, 320, 3), np.uint8); q2 = cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA); t[:q2.shape[0], :q2.shape[1]] = q2; cv2.putText(t, f, (4, 256), 0, .5, (0, 255, 255), 1); T.append(t)
    while len(T) % 5: T.append(np.zeros((262, 320, 3), np.uint8))
    if T: cv2.imwrite(f"{out}/sheet.jpg", np.vstack([np.hstack(T[k:k + 5]) for k in range(0, len(T), 5)]))
    print(open(f"{out}/index.txt").read())
main()
