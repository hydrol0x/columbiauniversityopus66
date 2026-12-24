#!/usr/bin/env python3
"""House numbers of the streets round the campus: assets/type/housenumbers.txt from the city's open address points
("NYC Address Points", data.cityofnewyork.us, set uf93-f8nk, public domain).
usage: cook_numbers.py points.json      (records with the_geom, house_number, house_number_suffix, full_street_name)
Lines: x y number street"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import ll2loc

LONG = {"AVE": "AVENUE", "ST": "STREET", "DR": "DRIVE", "PL": "PLACE", "PKWY": "PARKWAY", "BLVD": "BOULEVARD"}
def street(s):
    s = " ".join(s.split()); m = re.match(r"W (\d+) ST$", s)
    if m: n = int(m[1]); return "WEST %d%s STREET" % (n, "TH" if 10 < n % 100 < 20 else {1: "ST", 2: "ND", 3: "RD"}.get(n % 10, "TH"))
    return " ".join(LONG.get(w, w) if k else w for k, w in enumerate(s.split()))
out = set()
for a in json.load(open(sys.argv[1])):
    x, y = ll2loc(*a["the_geom"]["coordinates"])
    if -450 < x < 420 and -850 < y < 760: out.add("%.1f %.1f %s%s %s" % (x, y, a["house_number"], a.get("house_number_suffix", ""), street(a["full_street_name"])))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets/type/housenumbers.txt"), "w").write("\n".join(sorted(out, key=lambda l: (l.split(" ", 3)[3], l))) + "\n"); print(len(out), "numbers")
