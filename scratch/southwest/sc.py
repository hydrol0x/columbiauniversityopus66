import sys,os,cv2,numpy as np
sys.path.insert(0,os.getcwd()+'/tools'); import video_match as V
R=[]
for f,S in (('b1','1876 1880 1886 1888 1896 1900'),('b2','1904 1914 1920 1938 1940 1958 2014 96')):
    a=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/southwest/{f}.jpg')
    for k,s in enumerate(S.split()):
        r=a[360*k:360*k+360]; c,e,_,_=V.score(r[:,:640],r[:,1280:]); R.append((s,c,e)); print(s,'colour %.1f structure %.2f'%(c,e))
print('mean', np.mean([r[1] for r in R]).round(1), np.mean([r[2] for r in R]).round(3))
