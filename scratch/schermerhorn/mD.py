from two import *
XC=86.78
def t(n,a,b): x,e=tri(a,b); print('%-22s x %+.2f  y %+.2f  z %.2f  miss %.2f'%(n,x[0]-XC,x[1]-75.9,x[2]-47.6,e))
def e(n,ua,ub,va=2400,vb=2700): p,z1,z2=vert(ua,va,ub,vb); print('%-22s x %+.2f y %+.2f'%(n,p[0]-XC,p[1]-75.9))
e('door R edge',3320,3376); e('door frame R outer',3337,3400); e('colL left',3211,3211); e('colL right',3240.5,3254); e('colR left',3350,3420); e('colR right',3380.5,3454)
t('globe L',(3264,2413),(3275,2767)); t('globe R',(3407,2416.5),(3480,2770)); t('portico block FL top',(3227,2174),(3227.5,2485)); 
t('ped L cap FR',(3137,2514),(3090,2897)); e('pedL FL',3080,3020,2600,2960); e('pedL FR',3137,3077,2600,2960); e('pedL BL',3018,2933,2600,2960); e('pedR FL',3525,3653,2600,2960); e('pedR FR',3573,3720,2600,2960)
for n,u,v in (('ped L top',3077,2897),('ped L bottom',3077,2990),('ped R bottom',3720,2999)): print(n, Bc.onY(u,v,73.5)-[XC,47.6])
for n,(x,y) in dict(top_step_front=(520,1880),colbase_top=(440,1760),colbase_bot=(440,1838),floor_door=(700,1845),step1=(560,1890),step1b=(560,1910),step2=(560,1930),step2b=(560,1950),neckR=(940,725),capTop=(940,565)).items(): print(n,[ (A.onY(3130+x/4,2140+y/4,Y)-[XC,47.6]).round(2).tolist() for Y in (75.4,74.8,74.2,73.4,72.6)])
print('base profile corner SW: ',[ (A.onY(1867,v,73.98-o)-[55.64,47.6]).round(2).tolist() for v,o in ((2566,0.),(2583,.1),(2640,.1),(2650,.5),(2690,.5))])
