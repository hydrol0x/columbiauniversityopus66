import cv2,numpy as np,sys
lin=lambda c:(c/255.)**2.2
d=sys.argv[1]
def m(f,b): i=cv2.imread(d+'/'+f+'.jpg'); return [i[b[1]:b[3],b[0]:b[2],2-c].astype(float).mean() for c in range(3)]
for n,f,b,t in (('block front','court_overcast',(120,415,260,460),(48,63,29)),('block top','court_overcast',(130,378,265,400),(98,110,59)),('mound front','court_overcast',(350,440,470,500),(41,45,31)),('mound top','court_overcast',(370,405,460,430),(90,99,50)),('yew back','court_overcast',(220,330,330,380),(53,62,42)),('rhodo','court_overcast',(400,335,500,390),(76,85,54)),('straw','court_overcast',(530,385,620,440),(119,107,74)),('canes','court_overcast',(290,390,345,440),(74,55,44)),('big fall','court_overcast',(680,335,790,400),(100,86,66)),
  ('hedge L top','hedge_overcast',(150,340,330,390),(75,78,57)),('hedge R','hedge_overcast',(700,350,860,520),(48,51,35)),('uris ball','uris_overcast',(605,345,680,400),(31,32,25))):
    o=m(f,b); print('%-12s film %3d %3d %3d  ours %3d %3d %3d   lin ratio film/ours %.2f %.2f %.2f'%(n,*t,*o,*[lin(t[k])/lin(o[k]) for k in range(3)]))
