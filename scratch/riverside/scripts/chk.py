import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
R=json.load(open(sys.argv[1]));O='riverside/check/'
C=dict(hex=(255,120,255),asphalt=(255,255,0),concrete=(230,230,230),sett=(0,140,255),dirt=(40,90,160),gravel=(80,160,220),granite=(255,200,120),cobble=(0,100,255))
def po(r): return shapely.Polygon(r[0],r[1:])
def draw(nm,b,ppm,st=10,fill=True):
    v=V(*b,ppm,st);B=box(*b)
    def ps(rs,c,a=.0,w=1):
        for r in rs:
            g=po(r)
            if g.intersects(B):
                if a: v.fill(g,c,a)
                v.line(g,c,w)
    for q in R['woods']: ps([q['rings']],(0,90,0),.10 if fill else 0)
    for q in R['lawns']: ps([q['rings']],(0,220,0),.16 if fill else 0)
    for q in R['paths']: ps([q['rings']],C[q['mat']],.22 if fill else 0)
    for q in R['missing']: ps([q['rings']],{'road':(0,0,255),'sidewalk':(0,255,255),'island':(255,0,255)}[q['mat']],.18 if fill else 0)
    for q in R['parkway']: ps(q['polys'],(80,80,255),.12 if fill else 0); [v.line(np.array(c),(255,255,255)) for c in q.get('center',[])]
    ps(R['shore']['riprap'],(200,200,255),.2)
    for q in R['courts']: v.line(np.array(q['p']+q['p'][:1]),(255,128,0),2)
    for q in R['playgrounds']+R['areas']: ps([q['rings']],(0,200,255),0,2)
    if 'skatepark' in R: ps([R['skatepark']['rings']],(255,255,255),0,2)
    for q in R['rocks']: ps([q['rings']],(0,0,120),.35)
    for q in R['rail']['grates']: ps([q],(0,0,0),0,2)
    for q in R['rail']['portal']: ps([q],(255,255,255),0,2)
    for q in R['rail']['open_tracks']: v.line(np.array(q),(0,0,0),2)
    for q in R['walls']: v.line(np.array(q['p']),(0,0,255),3)
    for q in R['fences']: v.line(np.array(q['p']),(0,0,0),1)
    for q in R['guardrails']: v.line(np.array(q['p']),(0,255,128) if q['kind']=='wbeam' else (0,128,255),1)
    for q in R['stairs']:
        p=np.array(q['p']);v.line(p,(0,165,255),3);v.pt(*p[0],(0,165,255),5)
    for t in R['trees']:
        if B.contains(shapely.Point(t[:2])): v.pt(t[0],t[1],(0,255,0) if t[6]=='nyc' else (0,200,120),max(2,int(t[2]*.0127*ppm)),1 if t[6]=='nyc' else 2)
    for q in R['benches']:
        a=np.radians(q['yaw']);d=np.array([np.cos(a),np.sin(a)]);f=np.array([np.sin(a),-np.cos(a)]);c=np.array([q['x'],q['y']]);v.line(np.array([c-d,c+d]),(0,0,255) if q['src']!='osm' else (255,0,0),2);v.line(np.array([c,c+f*1.3]),(0,255,255),1)
    for q in R['lamps']: v.pt(q['x'],q['y'],(0,255,255) if q['src']=='osm' else (0,160,160),4)
    for q in R['parkway_lamps']: v.pt(q['x'],q['y'],(255,255,255),4)
    for q in R['monuments']: v.pt(q['x'],q['y'],(255,0,255),6);v.txt(q['x'],q['y'],q['name'][:22])
    v.save(O+nm+'.jpg')
S={'110_terrace_courts':((-560,-705,-320,-545),7),'111_113_slope':((-560,-500,-320,-340),7),'116_overlook':((-560,-200,-320,-40),7),'119_tennis':((-560,120,-320,280),7),'122_tomb':((-460,300,-300,500),7),'124_claremont_portal':((-570,500,-310,700),7)}
for k,(b,p) in S.items():
    if len(sys.argv)<3 or sys.argv[2] in k: draw(k,b,p)
if len(sys.argv)<3: draw('117_promenade',(-400,20,-320,130),13,5); draw('120_corner',(-400,195,-320,345),9,5)
