import os; os.environ['PJ']='p7.json'
import ray as R,numpy as np
from scipy.optimize import brentq
for s,(plate,ax) in {'1526a':((238,718),(362,520)),'1526b':((1122,962),(1212,850)),'1524a':((712,612),(818,500)),'1524b':((1226,742),(1302,680)),'1526c':((1487,1070),(1548,1010)),'1526d':((1680,1125),(1722,1080)),'1524c':((1467,803),(1518,755)),'1524d':((1602,840),(1640,805))}.items():
    sec=s[:4]; p=R.hit(sec,'x=98.30',plate[0]/4,plate[1]/4); f=lambda x: R.hit(sec,'x=%f'%x,ax[0]/4,ax[1]/4)[1]-p[1]
    xs=np.arange(97.4,98.31,.1); print(s,np.round(p,2),[round(f(x),2) for x in xs])
