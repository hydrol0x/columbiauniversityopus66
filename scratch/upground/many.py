# video_match helper: several mosaics at once
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground'); from multiprocessing import Pool
os.chdir('/tmp/claude-0/s/948675706019/scratchpad/upground'); import cv2; cv2.setNumThreads(1); import ortho
J=dict(nb=(-20,28,46,62,40,[(340,436)]),ce=(12,-50,46,20,40,[(280,342)]),ch=(40,-20,120,20,30,[(300,350),(880,962)]),av=(40,14,106,80,30,[(340,350),(750,892)]),ke=(40,-76,122,-38,30,[(256,300),(1202,1280)]),nw=(-60,40,-30,80,40,[(400,470)]),te=(-26,-62,46,-28,30,[(226,310)]))
def go(k): x0,y0,x1,y1,p,s=J[k]; ortho.main(k,x0,y0,x1,y1,p,secs=s); return k
if __name__=='__main__':
    with Pool(7) as p:
        for k in p.imap_unordered(go,sys.argv[1:] or list(J)): print(k,flush=True)
