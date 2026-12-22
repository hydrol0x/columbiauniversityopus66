import sys; sys.path.insert(0,'.'); import pnp; from pnp import *
pnp.P=json.load(open('poses.json')); P=pnp.P
solve('1536',[(187,190),(110,245),(95,312),(88,395)],[(146,155),(62,194),(52,261),(41,327)],39.4,extra=[(481.5*2.4,165*2.4,85.94,-191.02,47.55),(547*2.4,224*2.4,85.9,-139.2,42.6),(572*2.4,224*2.4,90.3,-139.2,42.6)])
json.dump(P,open('poses.json','w'))
