#!/usr/bin/env python3
"""Recipes for many invented heads at once: a line each below says who (sex, age, which drawn skin, how dark, hair), chance by the seed gives every measure of the face, so that no two belong to one pattern.
usage: more_heads.py tools/person/faces [NAME ...]      writes NAME.json there; then gnm.py, gnm_skin.py, hair.py and strands.py as for any other head"""
import json, os, sys, numpy as np
A, B, C, D, E_, F, G, H = 'young_caucasian_female', 'young_caucasian_male', 'young_asian_female', 'young_asian_male', 'young_african_female', 'young_african_male', 'onlytheghosts_young_eurasian_female', 'middleage_asian_male'
OC, OM, OF, FR = 'middleage_caucasian_female', 'old_caucasian_male', 'old_african_female', 'toigo_light_skin_male_freckles'
HEAL = {C: [[668, 1412, 30, 26, 0, 1], [692, 1382, 34, 34, 0, .95], [1362, 1384, 38, 30, 0, .95]], OF: [[735, 1458, 70, 32, 35, 1], [830, 1505, 76, 34, -10, .9], [1290, 1492, 118, 46, 0, 1], [1385, 1430, 56, 44, -35, 1]]}      # where these drawn skins have a mark that is not one of the skin
long_ = lambda end, part=.02, **k: dict(style='straight', end=end, part=part, gap=.0017, length=max(.36, 1.90 - end), mm=3, **k)
WHO = [      # name, sex, age, skin, tone, eyes, hair, hair's colour, more
    ('clara', 'w', 21, A, 1.0, 'blue', long_(1.42, -.020), 'light'), ('nadia', 'w', 22, G, 3.4, 'brown', long_(1.36, .004, wave=(.0045, .070)), 'dark'), ('yuna', 'w', 20, C, 1.6, 'dark', long_(1.49, -.024), 'black'),
    ('ama', 'w', 23, E_, 8.2, 'dark', dict(style='twists', length=.085, mm=3), 'black'), ('ife', 'w', 22, E_, 6.8, 'dark', dict(style='coils', length=.062, mm=3), 'black'), ('leila', 'w', 25, G, 4.4, 'hazel', dict(style='tail', mm=3), 'black'),
    ('greta', 'w', 24, A, .6, 'green', dict(style='tail', mm=3), 'red', dict(freckles=.30)), ('pia', 'w', 23, A, 2.2, 'hazel', long_(1.46, .018, wave=(.0035, .060)), 'brown'), ('mina', 'w', 26, C, 3.2, 'dark', dict(style='bun', high=.055, mm=3), 'black'),
    ('devi', 'w', 21, G, 5.4, 'dark', long_(1.34, .002), 'black'), ('sofia', 'w', 27, OC, 2.6, 'brown', dict(style='bun', high=.030, mm=3), 'dark'), ('zoe', 'w', 20, E_, 5.6, 'brown', dict(style='bun', high=.070, mm=3), 'black'),
    ('helen', 'w', 54, OC, 1.4, 'grey', long_(1.50, -.018), 'grey'), ('ruthie', 'w', 58, OF, 7.4, 'dark', dict(style='coils', length=.034, mm=2), 'salt'), ('tess', 'w', 22, A, 1.6, 'blue', long_(1.52, .024), 'light'),
    ('omar', 'm', 24, H, 4.2, 'brown', dict(style='swept', length=.075, mm=3), 'black', dict(beard=.008)), ('felix', 'm', 20, B, .9, 'blue', dict(style='swept', length=.090, mm=3), 'light'), ('jun', 'm', 21, D, 2.4, 'dark', dict(style='fade', length=.050, mm=3), 'black'),
    ('marcus', 'm', 26, F, 8.0, 'dark', dict(style='buzz', mm=4), 'black', dict(beard=.007)), ('leo', 'm', 22, B, 1.9, 'green', dict(style='fade', length=.036, mm=2.5), 'brown'), ('kofi', 'm', 22, F, 7.2, 'dark', dict(style='twists', length=.050, mm=3), 'black'),
    ('ravi', 'm', 23, H, 5.8, 'dark', dict(style='fade', length=.046, mm=3), 'black', dict(stubble=.6)), ('ben', 'm', 25, FR, 1.1, 'hazel', dict(style='swept', length=.060, mm=3), 'red', dict(beard=.010, freckles=.3)), ('wei', 'm', 24, D, 1.7, 'dark', dict(style='swept', length=.080, mm=3), 'black'),
    ('diego', 'm', 21, D, 4.0, 'brown', dict(style='coils', length=.040, mm=2.5), 'dark'), ('sam', 'm', 20, F, 6.0, 'brown', dict(style='coils', length=.055, mm=2.5), 'black'), ('noah', 'm', 27, B, 1.3, 'grey', dict(style='buzz', mm=6), 'brown', dict(stubble=.7)),
    ('paul', 'm', 57, OM, 1.5, 'blue', dict(style='swept', length=.050, mm=2.5), 'grey'), ('hugo', 'm', 48, OM, 2.8, 'brown', dict(style='fade', length=.030, mm=2.5), 'greying', dict(beard=.006)), ('ilir', 'm', 23, B, 2.6, 'hazel', dict(style='fade', length=.055, mm=3), 'dark', dict(stubble=.5))]
SHAPE = 'face_long chin_long head_wide jaw_wide cheekbones forehead_high head_deep brow_ridge forehead_steep nose_long nose_wide nose_out nose_root nose_hump nose_up eyes_apart eye_long eye_open eye_tilt eye_deep brow_high mouth_wide lip_up lip_low lips_out philtrum chin_out chin_wide ear_big ears_out neck_wide'.split()
WOMAN, MAN = dict(brow_ridge=-1.3, jaw_wide=-.7, chin_wide=-.9, neck_wide=-1.4, eye_open=.3, lip_up=.3, lip_low=.3, nose_wide=-.2), dict(brow_ridge=.4, jaw_wide=.3, chin_wide=.3)
def recipe(k, row):
    n, sex, age, skin, tone, eyes, hair, colour, *more = row; m = more[0] if more else {}; r = np.random.default_rng(9100 + 17 * k); a = dict(WOMAN if sex == 'w' else MAN); far = 'african' in skin; east = 'asian' in skin and 'middle' not in skin
    for c, v in (dict(nose_wide=.8, lip_up=1., lip_low=1., lips_out=.8) if far else dict(eye_deep=-.9, nose_root=-.8, brow_ridge=-.3) if east else {}).items(): a[c] = a.get(c, 0) + v      # half of what sets the drawn skins' people apart; chance is larger
    s = {c: round(float(np.clip(a.get(c, 0) + r.normal(0, .85), -2.2, 2.2)), 2) for c in SHAPE}; old = age >= 45; dark = colour in ('black', 'dark')
    d = dict(about='%s, %d, made by more_heads.py' % ('woman' if sex == 'w' else 'man', age), seed=9100 + 17 * k, age=age, weight=round(float(np.clip(r.normal(.3 if old else -.2, .8), -1.8, 1.8)), 2), asymmetry=round(float(r.uniform(.4, .8)), 2), shape=s)
    d['skin'] = {'from': skin, 'tone': tone, 'undertone': round(float(r.uniform(-.4, .5)), 2), 'flush': round(float(r.uniform(.9, 1.15)), 2), 'own': .3 if not far else .15, 'freckles': m.get('freckles', 0), 'moles': int(r.integers(1, 8)), 'spots': int(r.integers(0, 4)), 'shine': round(float(r.uniform(.2, .5)), 2)}
    if skin in HEAL: d['skin']['heal'] = HEAL[skin]
    d['eyes'] = dict(colour=eyes, droop=[round(float(v), 1) for v in r.uniform(0, 3 if old else 1.8, 2)]); d['brows'] = dict(colour='greying' if old else colour if colour in ('black', 'dark', 'brown', 'light') else 'light', wide=round(float(r.uniform(.8, 1.2) * (.9 if sex == 'w' else 1.1)), 2), dense=round(float(r.uniform(.65, 1.1)), 2), arch=round(float(r.uniform(-.5, .8)), 2), high=round(float(r.uniform(-.6, .8)), 2))
    d['hair'] = dict(hair, colour=colour, recede=round(float(r.uniform(-2, 1) if sex == 'w' else r.uniform(0, 10 if old else 4)), 1)); d['lashes'] = round(float(r.uniform(.9, 1.15) if sex == 'w' else r.uniform(.7, .95)), 2); d['tired'] = round(float(r.uniform(.3, .6) if old else r.uniform(0, .3)), 2)
    if sex == 'm': d['facial_hair'] = {'stubble': m.get('stubble', .75 if m.get('beard') else round(float(r.uniform(0, .35)), 2)), 'mm': .8, **({'beard': m['beard']} if m.get('beard') else {})}
    return n, d
if __name__ == '__main__':
    for k, row in enumerate(WHO):
        n, d = recipe(k, row)
        if len(sys.argv) < 3 or n in sys.argv[2:]: json.dump(d, open('%s/%s.json' % (sys.argv[1], n), 'w'), indent=1); print(n, end=' ')
    print()
