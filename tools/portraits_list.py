#!/usr/bin/env python3
"""tests/portraits.txt for the ready characters in all their outfits (web/characters.json): the three views of that file, once for each outfit, and the empty view once for each character.
usage: portraits_list.py [ID ...] > LIST;  then --shots LIST DIR --size 640 800 --frames 24 and tools/portraits.py DIR 70"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = json.load(open(R + '/web/characters.json')); blocks = open(R + '/tests/portraits.txt').read().split('person off\n')[1:]
for c in C:
    if len(sys.argv) > 1 and c['id'] not in sys.argv[1:]: continue
    mine = next(b for b in blocks if re.search(rf"^{c['id']} at:", b, re.M)); bg = next(b for b in blocks if b.startswith(c['id'] + '_bg')); person, view = re.search(r'^person .*$', mine, re.M)[0], re.search(rf"^{c['id']}( at:.*)$", mine, re.M)[1]
    print('person off\n' + bg, end='')
    for n, o in enumerate(c.get('others', []), 1): print(f"person off\n{person}\nlook {json.dumps({**c['look'], **o})}\nsmile 1.2\n{c['id']}{n}{view}")
