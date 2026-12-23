exec(open('obs3.py').read())
OBS=[(o[:5]+(o[5]+'w',)+o[6:] if o[0] in (1504,1510,1576) else o) for o in OBS]
INIT.update({k+'w':v for k,v in INIT.items()})
