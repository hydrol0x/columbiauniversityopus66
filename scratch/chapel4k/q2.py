from fit import *
def U(p): return np.round([8.80-p[1],p[2],p[0]-65.65],3)
a='tour:896'; o=lambda x,y:(2200+x,960+y)
for uu in (15.45,15.56,15.66):
  print('die side u',uu)
  for n,p in dict(s2top=(1003,848),s2bot=(1003,872),s3top=(1137,893),s3bot=(1139,925),s4top=(1280,950),ground=(1283,980),torus_bot_r=(1283,868)).items(): print(' ',n,U(on(a,o(*p),1,8.80-uu)))
for n,p,ax,val in [('sill left end',(603,588),0,65.65-.04),('upper block left face, foot front',(885,700),1,8.8-15.75),('lamp base fl',(690,585),2,47.26),('lamp base fr',(875,592),2,47.26),('lamp base r back',(963,585),2,47.26),('base plate bottom fl',(690,585),2,47.2),
   ('scroll foot l',(1200,722),2,46.83),('scroll foot r',(1290,682),2,46.83),('slab1 corner front l',(1240,755),2,46.75),('slab r',(1352,712),2,46.75),('torus corner l',(1285,850),2,46.37),('torus corner r',(1418,800),2,46.37),('die front l bottom',(1283,980),2,45.95),('die front r bottom',(1418,932),2,45.95)]:
    q=on(a,o(*p),ax,val); print(n,U(q))
