from late import *
import json
E={}
for s in F+[10,16,96,128,150,160,168,216,228,382,436,800,980]: E[s]=load(s,'after')['ev']
json.dump(E,open(S+'sky/ev.json','w')); print(E)
