# ray.py VIEW name u v plane value ... : where the ray through a pixel of the 1817 px wide view meets x=, y= or z=value, or plane "w": the west-east ridge slopes, "n": north-south
import sys,json,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); a=sys.argv[1:]; sys.argv=['film.py']
src=open(S+'film.py').read(); src=src[:src.index('def main(a)')]; g={'__name__':'x','__file__':S+'film.py'}; exec(compile(src,'film.py','exec'),g); v=g['v']
f,s=g['view'](a[0]); mine=json.load(open(S+'chapel4k/poses.json')); c=mine.get(f+':'+s) or g['cam'](f,s); g['size'](3840,2160); C=np.array(c[:3]); 
for q in range(1,len(a),5):
    n,U,V,ax,val=a[q],float(a[q+1])*3840/1817,float(a[q+2])*3840/1817,a[q+3],float(a[q+4]); P=v.unproject(np.array([[U,V]]),np.array([1.]),c)[0]; d=P-C; k='xyz'.index(ax); t=(val-C[k])/d[k]; print(f'{n:10} ',(C+d*t).round(2), 'dist',round(float(t*np.linalg.norm(d)),1))
