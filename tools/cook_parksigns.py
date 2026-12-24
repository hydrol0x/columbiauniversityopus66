#!/usr/bin/env python3
"""Parking and standing rules of the streets round the campus: assets/type/streetrules.txt from the city's open register of its signs
("Parking Regulation Locations and Signs", data.cityofnewyork.us, set nfid-uabd, public domain).
usage: cook_parksigns.py register.json      (the records with sign_x_coord 992800..996200 and sign_y_coord 230800..236500)
Lines: P x y side support street   a post: where along the street, on which side, DR rail LP lamp TS signal
       S kind wide high arrow | words | line | line ...   its plates from the top; kind G rule, B broom, C meter, E loading, D reserved, Z zone, I the car share's own; arrow 0 none, 2 both ways, N E S W"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import sp2loc

STREET = {"CATHEDRAL PARKWAY": "Cathedral Parkway", "WEST 110 STREET": "Cathedral Parkway", "LASALLE STREET": "La Salle Street", "LA SALLE STREET": "La Salle Street"}
def street(s):
    s = " ".join(s.split())
    if s in STREET: return STREET[s]
    m = re.match(r"WEST (\d+) STREET", s)
    if m: n = int(m[1]); return "West %d%s Street" % (n, "th" if 10 < n % 100 < 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
    return s.title()

DAY = "MONDAY|TUESDAY|WEDNESDAY|THURSDAY|FRIDAY|SATURDAY|SUNDAY"
def nice(t):
    t = t.replace("&", " & "); t = re.sub(r"(\d)(AM|PM)", lambda m: m[1] + m[2].lower(), t); t = re.sub(r"(am|pm|\d)\s*(?:-|TO)\s*(\d)", r"\1 - \2", t); t = re.sub(r"([A-Z])-([A-Z])", r"\1 - \2", t)
    return " ".join(w if re.match(r"[\d&-]", w) or w == "HMP" else w.capitalize() for w in t.split()).replace("Mon & Thurs", "Monday Thursday").replace("Tues & Fri", "Tuesday Friday")
def lines(t):
    """days on one line, hours on the next, in the order of the register"""
    out = []; t = t.strip()
    pat = re.compile(r"((?:EXCEPT )?(?:%s|SCHOOL DAYS|ALL DAYS|MAY-OCTOBER|MARCH-NOVEMBER|MON|TUES|WED)(?:\s*(?:-|&|\s)\s*(?:%s|THURS|FRI))*)|([\d:]+\s*(?:AM|PM)?\s*(?:-|TO)\s*[\d:]+\s*(?:AM|PM))" % (DAY, DAY)); p = 0
    for m in pat.finditer(t):
        if t[p:m.start()].strip(): out.append(t[p:m.start()].strip())
        out.append(m[0].strip()); p = m.end()
    if t[p:].strip(): out.append(t[p:].strip())
    return [nice(q) for q in out]

def plate(d):
    c, t = d["sign_code"], re.sub(r"\((?!SANITATION|SYMBOL|BUS).*?\)|\(SUPER.*$", "", d["sign_description"]).strip(); w, h = (float(q) for q in re.match(r"([\d.]+) X ([\d.]+)", d["sign_size"]).groups())
    two = "<" in t; one = not two and ("-->" in t or "SINGLE ARROW" in t); t = re.sub(r"<?-+>|W/ ?SINGLE ARROW", " ", t); t = " ".join(t.split()); a = "2" if two else (d.get("arrow_direction") or "2")[0] if one else "0"
    if c.startswith("SI-2012") or c.startswith("SI-2646"): return "I", w, h, "0", ["1" if c.startswith("SI-2012") else "2"]
    if c.startswith("SI") or c.startswith("SP-477") or c in ("SR-1671", "PS-49D"): return None
    if c == "PS-9A": return "Z", w, h, "0", []
    if c == "PS-7A": return "D", w, h, "0", ["METERS ARE", "Not in effect", "above times"]
    if "BROOM" in t: return "B", w, h, a, lines(t.split(")", 1)[1])
    m = re.match(r"(\d) HMP (.*)", t)
    if m: return "C", w, h, a, [m[1]] + lines(m[2])
    m = re.match(r"(NO (?:PARKING|STANDING|STOPPING)) ?(.*)", t)
    if m: return "G", w, h, a, [m[1]] + ([m[2].capitalize()] if m[2] in ("ANYTIME", "FIRE ZONE") else lines(m[2]))
    if "ANGLE PARKING" in t: return "D", w, h, a, (["BACK IN"] if "BACK" in t else []) + ["ANGLE PARKING", "Only"]
    if "CARSHARE" in t: return "D", w, h, a, ["CARSHARE", "Parking only", "Others", "No standing", "Anytime"]
    m = re.match(r"(?:TRUCK \(SYMBOL\) |NLZ \(SYMBOL\) )(TRUCK LOADING|LOADING|FARMERS MARKET) ONLY ?(.*)", t)
    if m: return "E", w, h, a, [m[1], "Only"] + lines(m[2])
    m = re.match(r"(?:CROSS|STAR|BUS) \(SYMBOL\) (.*)", t)
    if m:
        q = m[1]
        for k, v in (("DOCTOR LICENSE PLATES ONLY", ["DOCTOR", "License plates only"]), ("AMBULETTE ONLY", ["AMBULETTE", "Only"]), ("AVO DEPT OF EDUCATION", ["AUTHORIZED", "Vehicles only", "Dept of Education"]), ("AVO FIRE DEPARTMENT", ["AUTHORIZED", "Vehicles only", "Fire Department"]),
                     ("AVO NATIONAL PARK SERVICE", ["AUTHORIZED", "Vehicles only", "Park Service"]), ("AVO DEPT OF HEALTH & MENTAL HYGIENE", ["AUTHORIZED", "Vehicles only", "Dept of Health"]), ("NON-MTA BUS LAYOVER ONLY", ["BUS LAYOVER", "Only"]), ("AUTHORIZED VEHICLES ONLY", ["AUTHORIZED", "Vehicles only"])):
            if q.startswith(k): r = q[len(k):].split("NO ENGINE")[0].split("CONSUL")[0].split("D/S")[0]; return "D", w, h, a, v + lines(r)
    print("left out:", c, t, file=sys.stderr); return None

D = json.load(open(sys.argv[1])); G = collections.OrderedDict()
for d in sorted(D, key=lambda d: (d["on_street"], d["from_street"], d["side_of_street"], float(d["distance_from_intersection"]), d["sign_code"])):
    if d.get("record_type") == "Current": G.setdefault((d["on_street"], d["from_street"], d["to_street"], d["side_of_street"], d["distance_from_intersection"]), []).append(d)
out, n = ["# from the city's register of its parking signs by tools/cook_parksigns.py: see there"], 0
for k, g in G.items():
    if any(d.get("support") == "BUSPOLE" for d in g): continue
    x, y = sp2loc(float(g[0]["sign_x_coord"]), float(g[0]["sign_y_coord"])); s, seen = [], set()
    if abs(x) > 430 or abs(y) > 640: continue
    for d in g:
        if d["sign_code"] in seen or not re.match(r"[\d.]+ X", d.get("sign_size", "")): continue
        seen.add(d["sign_code"]); p = plate(d)
        if p: s.append(p)
    s.sort(key=lambda p: "GBEDCZI".index(p[0])); h = 0; keep = []
    for p in s:
        if h + p[2] <= 60: h += p[2]; keep.append(p)
    if not keep: continue
    sup = next((d["support"] for d in g if d.get("support") not in (None, "SAME")), "DR"); out.append("P %.1f %.1f %s %s %s" % (x, y, k[3], sup if sup in ("LP", "TS") else "DR", street(k[0])))
    for kind, w, h, a, L in keep: out.append("S %s %g %g %s %s" % (kind, w, h, a, "".join("|" + q for q in L))); n += 1
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets/type/streetrules.txt"), "w").write("\n".join(out) + "\n"); print(sum(q[0] == "P" for q in out), "posts,", n, "plates")
