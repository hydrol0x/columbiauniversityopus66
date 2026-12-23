from ph import *
p=np.load('ph.npy')
f=lambda a,b:(2703.4+a*1065/1700,1243+b*1065/1700)
print('ridge N',onx(*f(540,347),-108.76,p)); print('ridge mid',onx(*f(880,368),-108.76,p)); print('ridge S', onx(*f(1110,381),-108.76,p))
for nm,x,pt in [('ch1 W face top L',-115.1,(605,307)),('ch1 top R',-115.1,(665,303)),('ch1 base L',-115.1,(610,385)),('ch1 base R',-115.1,(663,415)),('ch3 top L',-115.1,(1117,345)),('ch3 top R',-115.1,(1180,340)),('ch3 base R',-115.1,(1180,443)),('ch1 mid cap',-115.1,(663,322)),('skyl a',-113,(742,370)),('skyl b',-113,(790,398)),('skyl c',-113,(832,400)),('skyl d',-113,(800,372))]: print(nm,onx(*f(*pt),x,p))
print('eave corners, on plane x=-118.6'); 
for nm,(u,v) in dict(crest=(3022,1512),crestbase=(3022,1525),cotop=(3022,1530),corbot=(3022,1536)).items(): print(nm,onx(u,v,-118.65,p))
for nm,(u,v) in dict(S_crest=(3638,1545),S_cotop=(3636,1553),S_bot=(3636,1561)).items(): print(nm,onx(u,v,-118.65,p))
print('Math eave (wall plane)'); 
for nm,(u,v) in dict(top=(1530,1440),bot=(1530,1462),belt=(1560,1531),beltb=(1560,1552),sw_top=(2452,1488),sw_bot=(2452,1507),ridge=None or (1660,1370)).items(): print(nm,onx(u,v,-118.4 if 'belt' not in nm else -117.4,p) if nm!='ridge' else onx(u,v,-108.8,p))
print('Havemeyer eave', onx(1290,1420,-118.8,p), onx(1290,1437,-118.8,p),'belt',onx(1270,1517,-117.8,p))
print('base corner',onx(2986,1950,-118.0,p),onx(2986,1950,-118.3,p),'S',onx(3632,1950,-118.0,p), 'corner brick S', onx(3618,1700,-117.55,p))
