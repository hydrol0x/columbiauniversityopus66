import cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'
def parts(n):
    a=cv2.imread(D+n+'.jpg'); h,w=a.shape[:2]; return (a[:h//2],a[h//2:]) if n.split('_')[-1] in ('jj1592','bs1252') else (a[:,:w//2],a[:,w//2:])
for name,b,f in (('low226','a226','F_low226'),('low222','a222','F_low222'),('low264','a264','F_low264'),('plaza190','a190','F_pl190'),('johnjay1592','m7_jj1592','F_jj1592'),('stairhead1252','m9_bs1252','F_bs1252'),('walls260','n4_tw260','F_tw260'),('walls204','n4_tw204','F_tw204'),('cheeks200','n3_ch200','F_ch200'),('southlawn166',None,'F_sl166'),('hamilton1374',None,'F_hm1374')):
    film,after=parts(f); L=[film]+([parts(b)[1]] if b else [])+[after]; h=min(1000,film.shape[0]); k=h/film.shape[0]; w=int(film.shape[1]*k); L=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA) for i in L]
    for i,t in zip(L,['film','before','after'] if b else ['film','after']): cv2.putText(i,t,(12,34),0,1.1,(0,255,255),2)
    cv2.imwrite(D+'final_%s.jpg'%name,(np.vstack if w>1.7*h else np.hstack)(L),[1,90])
