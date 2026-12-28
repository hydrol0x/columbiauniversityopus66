# the text of the programs of heads, as a browser gets them, compiled there
import re,json,subprocess,sys,os
T='/work/face/engine/tree/'
H=open(T+'src/gl.h').read(); es=re.search(r'#define GLSL_ES "(.*?)"\n',H)[1].encode().decode('unicode_escape')+'#define LIFTED\n'
sys.path.insert(0,T+'tools')
def src(f,d=0):
    o=[]
    for l in open(T+'shaders/'+f).read().split('\n'):
        q=re.match(r'#include "([^"]+)"',l); o+=src(q[1],d+1) if q and d<4 else [l]
    return o
h=open(T+'src/world.h').read(); m=re.search(r'enum\s+Mat\b[^{]*\{(.*?)\};',h,re.S); num={}; n=0
for e in re.sub(r'//[^\n]*|/\*.*?\*/','',m[1],flags=re.S).split(','):
    e=e.strip()
    if not e: continue
    a,_,b=e.partition('=')
    if b.strip(): n=int(b,0) if b.strip()[0].isdigit() else num.get(b.strip(),n)
    num[a.strip()]=n; n+=1
val=lambda x: num[x.strip()] if x.strip() in num else eval(re.sub(r'\b[ML]_\w+',lambda q:str(num.get(q[0],0)),x),{})
ids='const int '+','.join('%s=%d'%(a,val(b)) for a,b in re.findall(r'^ID\((\w+),\s*([^)]+)\)',open(T+'src/shader_ids.inc').read(),re.M))+';\n'
def text(f,d,tier,shares): 
    t='#define TIER %d\n#define SMN %d.\n'%(tier,{0:1024,1:2048,2:2048}[tier])+('#define SHARES\n' if shares else '')
    return es+t+d+ids+'\n'.join(src('frame.glsl')+src(f))+'\n'
OUT="layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;"
def single(s):
    at=s.find(OUT)
    if at<0: return s
    s=s.replace(OUT,"layout(location = 0) out uvec4 oAll; vec4 o0, o1, o2;\nvoid allInOne() { uvec4 a = uvec4(clamp(o0, 0., 1.) * 255. + .5), b = uvec4(clamp(o1, 0., 1.) * vec4(1023., 1023., 1023., 3.) + .5); oAll = uvec4(a.x | a.y << 8 | a.z << 16 | a.w << 24, b.x | b.y << 10 | b.z << 20 | b.w << 30, packHalf2x16(o2.xy), packHalf2x16(o2.zw)); }\n"); f=at
    while True:
        f=s.find('void main()',f)
        if f<0: return s
        b=s.index('{',f); e=b; d=0
        while True:
            if s[e]=='{': d+=1
            elif s[e]=='}':
                d-=1
                if not d: break
            e+=1
        m=s[b:e].replace('return;','{ allInOne(); return; }')+' allInOne(); '; s=s[:b]+m+s[e:]; f=b+len(m)
JOBS=[('face','face.vert','face.frag',''),('face shadow','face.vert','face.frag','#define SHADOW\n'),('skin light','fs.vert','light.frag','#define SKIN\n'),('scatter across','fs.vert','ownscatter.frag','#define FIRST\n'),('scatter down','fs.vert','ownscatter.frag',''),('light','fs.vert','light.frag','')]
def programs(tier=2,shares=False): return [dict(name=n,vs=text(v,d,tier,shares),fs=(single if shares and 'SKIN' not in d and 'SHADOW' not in d and f=='face.frag' else str)(text(f,d,tier,shares))) for n,v,f,d in JOBS]
if __name__=='__main__':
    P=[]; 
    for t in (0,1,2):
        for s in (False,True): P+= [dict(p,name='%s tier %d%s'%(p['name'],t,' shares' if s else '')) for p in programs(t,s)]
    O='/work/face/engine/out/'; json.dump(P,open(O+'programs.json','w')); 
    print(subprocess.run(['node',O+'../bin/compile.js',O+'programs.json'],capture_output=True,text=True,env=dict(os.environ,NODE_PATH=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip())))
