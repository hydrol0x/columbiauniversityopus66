import cv2,numpy as np,sys
def m(f,name,box):
    a=cv2.imread(f).astype(float); h,w=a.shape[:2]; hw=w//2; x0,y0,x1,y1=box
    A=a[y0:y1,x0:x1]; B=a[y0:y1,hw+x0:hw+x1]
    s=lambda t:(np.round(t.reshape(-1,3).mean(0)[::-1]).astype(int), 'sd %.1f'%cv2.cvtColor(t.astype(np.uint8),6).std(), 'fine %.1f'%(cv2.cvtColor(t.astype(np.uint8),6).astype(float)-cv2.GaussianBlur(cv2.cvtColor(t.astype(np.uint8),6).astype(float),(0,0),4)).std())
    print(f,name,'film',*s(A),'| ours',*s(B))
m('P_254.jpg','mid block top',(750,910,1090,975)); m('P_254.jpg','left stone',(650,920,715,1060)); m('P_254.jpg','right stone',(1130,920,1190,1060)); m('P_254.jpg','mid low',(750,1045,1090,1078)); m('P_254.jpg','marble',(690,815,1160,880))
m('P_240.jpg','mid top',(630,650,1110,760)); m('P_240.jpg','mid low',(690,840,1100,950)); m('P_240.jpg','left',(500,680,605,940)); m('P_240.jpg','right',(1140,680,1235,940)); m('P_240.jpg','slab top',(500,985,1250,1025)); m('P_240.jpg','slab front',(300,1045,1400,1075)); m('P_240.jpg','marble',(560,570,1180,640))
