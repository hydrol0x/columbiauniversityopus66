import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'
def lin(i): return (i[:,:,::-1]/255.)**2.2
def c(n,name,fb,ob=None):
    i=lin(cv2.imread(D+n)); w=i.shape[1]//2; ob=ob or fb; f=i[fb[1]:fb[3],fb[0]:fb[2]].reshape(-1,3); o=i[ob[1]:ob[3],w+ob[0]:w+ob[2]].reshape(-1,3); a,b=f.mean(0),o.mean(0); print('%-16s film %s ours %s  film/ours %s  sd %.2f %.2f'%(name,a.round(3),b.round(3),(a/b).round(2),f.mean(1).std()/f.mean(),o.mean(1).std()/o.mean()))
if __name__=='__main__':
    P=sys.argv[1]; k=1/.6
    B=lambda *b:[int(v*k) for v in b]
    c(P+'low226.jpg','tread',B(430,550,560,600),B(400,560,520,620)); c(P+'low226.jpg','tread2',B(560,400,640,460),B(350,470,480,530)); c(P+'low226.jpg','riser',B(120,470,200,500),B(60,570,140,600)); c(P+'low226.jpg','landing',B(180,230,330,270),B(140,192,240,200)); c(P+'low226.jpg','redbldg',B(520,20,560,45),B(490,25,520,45))
    k=1300/900; c(P+'pl190.jpg','pl tread',B(300,960,500,975),B(300,985,480,1000)) if 0 else None
    i=lin(cv2.imread(D+P+'pl190.jpg')); w=i.shape[1]//2; k=w/900.
    def m(x0,y0,x1,y1,off): q=i[int(y0*k):int(y1*k),off+int(x0*k):off+int(x1*k)].reshape(-1,3); return q.mean(0).round(3)
    print('pl tread f',m(300,297,480,307,0),'o',m(250,312,420,325,w)); print('pl riser f',m(200,256,400,268,0),'o',m(100,370,300,385,w)); print('pl kerb f',m(120,395,220,405,0),'o',m(100,510,300,530,w)); print('brick f',m(100,560,500,660,0),'o',m(150,600,450,660,w))
