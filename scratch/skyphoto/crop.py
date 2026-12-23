import sys; a=sys.argv; D,out,i=a[1:4]; x0,y0,x1,y1=[float(v) for v in a[4:8]]; sys.argv=['cm',D]; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/skyphoto'); import cm,cv2,numpy as np,json
J=cm.J; o=cv2.imread(cm.S+'skytime/'+D+'/p%s.jpg'%i); H,W=o.shape[:2]; H2=int(1080); p=cv2.imread(cm.S+'ownphotos/img/'+J[int(i)][1]); h,w=p.shape[:2]; fit=json.load(open(cm.S+'skyphoto/allcams.json'))[i]['fit']; W2=1920; f=np.zeros((1080,1920,3),np.uint8)
if fit=='w' and w/h>=W/H: nh=int(h*1920/w); y=(1080-nh)//2; f[y:y+nh]=cv2.resize(p,(1920,nh),interpolation=cv2.INTER_AREA)
else: k=cv2.resize(p,(int(w*1080/h),1080),interpolation=cv2.INTER_AREA); q=min(1920,k.shape[1]); f[:,(1920-q)//2:(1920-q)//2+q]=k[:,(k.shape[1]-q)//2:(k.shape[1]-q)//2+q]
o=cv2.resize(o,(1920,1080),interpolation=cv2.INTER_CUBIC); c=lambda m:m[int(y0*1080):int(y1*1080),int(x0*1920):int(x1*1920)]; cv2.imwrite(out,np.vstack([c(f),c(o)]))
