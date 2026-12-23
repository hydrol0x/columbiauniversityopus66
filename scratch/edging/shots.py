# shots.py TAG VIEW...: our picture (4K) of many film views in one go -> r/TAG_film_sec.jpg     (video_match)
import sys,os,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; src=open(S+'film.py').read(); exec(src.split("\ndef main(")[0])
os.makedirs(S+"edging/r",exist_ok=True); tag=sys.argv[1]; e=None; O=S+'edging/r/'
for q in sys.argv[2:]:
    f,s=view(q); size(3840,2160); e=e or v.Engine('/tmp/edg%d'%os.getpid(),tex=2048,frames=12)
    r=e.shot('s',cam(f,s),preset(f,s)); cv2.imwrite(f'{O}{tag}_{f}_{s}.jpg',r.rgb,[1,93]); print(q,flush=True)
e.close()
