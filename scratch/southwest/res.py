import re
p='tools/campus_layout.py'; s=open(p).read()
R=re.compile(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',re.S)
H=[m.groups() for m in R.finditer(s)]; print(len(H)); O=[]
def lines(t): return t.splitlines(True)
# 0 levels
m,t=lines(H[0][0]),lines(H[0][1]); assert m[3].startswith('_z_south'); O.append(''.join(t)+''.join(m[3:]))
# 1 lawns
O.append(H[1][0].replace('R(41.0, -203.4, 44.3, -142.6)','R(41.0, -203.4, 44.9, -142.6)')); assert '44.9' in O[-1]
# 2 stairs
t=lines(H[2][1]); O.append(t[0]+H[2][0])
# 3 hedges
m,t=lines(H[3][0]),lines(H[3][1]); assert len(m)==8 and len(t)==11,(len(m),len(t))
for i,x in enumerate(t): print(i,x[:70].rstrip())
for i,x in enumerate(m): print('m',i,x[:70].rstrip())
assert '-41.6, -122.4' in t[6] and '-51.6, -188' in t[7]
O=[o for o in O if o is not None]; O.append(m[0]+''.join(t[1:6])+m[4]+m[5]+''.join(t[8:]))
# 4 points
m,t=lines(H[4][0]),lines(H[4][1]); O.append(m[0]+t[1]+t[2])
# 5 lamps in hedges
m,t=lines(H[5][0]),lines(H[5][1]); O.append(m[0]+m[1].replace('(44.0, y)','(42.5, y)'))
# 6 lamp list
t=H[6][1]; a='(-75.4, -150.0), (-75.5, -162.7), '; assert a in t and '(-49.6, -200), ' in t; O.append(t.replace(a,'(-75.47, -162.3), (-75.47, -174.9), (-50.6, -131.9), ').replace('(-49.6, -200), ',''))
# 7 bins
t=H[7][1]; assert '(-49.6, -121), ' in t and '(-49.2, -146), ' in t; O.append(t.replace('(-49.6, -121), ','').replace('(-49.2, -146), ',''))
assert len(O)==len(H)==8; it=iter(O); s=R.sub(lambda m: next(it),s); open(p,'w').write(s)
p='tests/walks.txt'; s=open(p).read(); s=R.sub(lambda m:m.group(1)+m.group(2),s); open(p,'w').write(s)
