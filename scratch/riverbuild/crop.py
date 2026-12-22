import sys, pickle; from PIL import Image, ImageDraw; from shapely.geometry import box
x0,y0,x1,y1=map(float,sys.argv[1:5]); L=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/lay.pkl','rb')); S=900/max(x1-x0,y1-y0)
C=dict(paint=(255,255,255),rp_yellow=(255,200,0),road=(80,80,84),curb=(255,0,0),rp_isl=(90,160,60),rp_conc=(200,200,200),rp_hex=(170,165,190),rp_path=(120,120,160),rp_grass=(130,170,80),rp_wood=(120,90,60),rp_edge=(170,120,60),rp_dirt=(190,140,80))
im=Image.new('RGB',(int((x1-x0)*S),int((y1-y0)*S)),(255,0,255)); d=ImageDraw.Draw(im); T=lambda c:[((x-x0)*S,(y1-y)*S) for x,y in c]
b=box(x0,y0,x1,y1)
for n,g in L['LAY']:
    q=g.intersection(b)
    for p in (q.geoms if hasattr(q,'geoms') else [q]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        from shapely import constrained_delaunay_triangles as cdt
        for t in cdt(p).geoms: d.polygon(T(t.exterior.coords),fill=C.get(n,(0,120,200)))
import math
for x in range(math.ceil(x0/5)*5,int(x1)+1,5): d.line([((x-x0)*S,0),((x-x0)*S,900)],fill=(0,0,0)); d.text(((x-x0)*S+2,2),str(x),fill=(0,0,0))
for y in range(math.ceil(y0/5)*5,int(y1)+1,5): d.line([(0,(y1-y)*S),(900,(y1-y)*S)],fill=(0,0,0)); d.text((2,(y1-y)*S+2),str(y),fill=(0,0,0))
im.save(sys.argv[5])
