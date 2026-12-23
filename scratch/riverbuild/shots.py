import json,math,sys
RB='/tmp/claude-0/s/948675706019/scratchpad/riverbuild/'; PH='/tmp/claude-0/s/948675706019/scratchpad/riverside/photos/'
L=json.load(open(PH+'photos.json')); L=L['photos'] if isinstance(L,dict) and 'photos' in L else L; names=sys.argv[2:]; out=[]
for q in L:
    f=q['file'].replace('.jpg','')
    m=[n for n in names if n in f]
    if not m or q.get('x') is None or q.get('heading') is None: continue
    from PIL import Image
    w,h=Image.open(PH+q['file']).size; v=2*math.degrees(math.atan(math.tan(math.radians(q['hfov']/2))*h/w)); pre='golden' if 'd7188684' in f else 'clear' if 'haer' in f else 'overcast'
    out.append(f"{f} {pre} {q['x']} {q['y']} {q['eye']} {q['heading']} {q.get('pitch',0) or 0} {v:.1f} {w}x{h}"); print(out[-1], q.get('shows','')[:90])
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
