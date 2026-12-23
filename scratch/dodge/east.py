from solve import *
XE,XW,YS,YN=-55.04,-117.8,-88.85,-71.6
p=.3; q=1.25
P={
188:[(80,70,XE+p,YS-p,'str'),(195.5,95,XE+p,YN+p,'str'),(80,20,XE,YS,'sof'),(196,54,XE,YN,'sof'),(80,5,XE+q,YS-q,'top',.6),(204,43,XE+q,YN+q,'top',.6),(32,104,XW-q,YS-q,'top',.5)],
160:[(158,118.5,XE+p,YS-p,'str'),(230,134.5,XE+p,YN+p,'str'),(159,80,XE,YS,'sof'),(229.7,102,XE,YN,'sof'),(160,68,XE+q,YS-q,'top',.6),(236.5,95,XE+q,YN+q,'top',.6),(43,122,XW-q,YS-q,'top',.5)],
192:[(33,36.5,XE+p,YS-p,'str'),(173,65.5,XE+p,YN+p,'str'),(174,22,XE,YN,'sof'),(183,7,XE+q,YN+q,'top',.6),(31,100,XE,YS,None),(169.5,140,XE,YN,None)],
}
P[192]=[a for a in P[192] if a[4] is not None]+[(30.5,None,XE,YS,50.),(169.5,None,XE,YN,48.)]
P[188]+=[(71,None,XE,YS,49.),(193,None,XE,YN,49.)]
P[160]+=[(228.5,None,XE,YN,48.)]
C,L=solve(P,{188:(-25,-105,130,8),160:(-5,-115,125,5),192:(-32,-100,130,8)},{'str':61,'sof':70,'top':72.5},gwalk)
save(C)
