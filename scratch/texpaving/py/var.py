"""var.py : one view, several versions of the shader in one run (the file is put back afterwards)"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; X=S+'texpaving/'; W=os.getcwd(); p=W+'/shaders/gbuffer.frag'; q=W+'/shaders/paving.glsl'; T=open(p).read(); Q=open(q).read(); O=[]
V=[('full',p,[]),('no ao',p,[("ao *= 1. - .3 * open;","")]),('flat normals',p,[("if (brk) {                                          //","if (brk) { N = gN; //")]),('no parallax',p,[("disp > 0. && dist < (brk ? 14. : 45.)","disp > 0. && !brk && dist < 45.")]),('no drift',p,[("(1. + drift * vec3(.24, .17, .07))","1.")]),('running bond',q,[("if (kind == 1) {","if (kind == 7) {")]),('no fill',p,[("smoothstep(.70, .80, fill)","0."),("smoothstep(.31, .22, fill)","0.")])]
try:
    for n,f,L in V:
        t=T if f==p else Q
        for a,b in L: assert t.count(a)==1,(n,a,t.count(a)); t=t.replace(a,b)
        open(f,'w').write(t); f2,s=F.view('tour:'+sys.argv[1]); F.size(1920,1080); e=v.Engine('/tmp/va%d'%os.getpid(),tex=2048,frames=10); r=e.shot('s',F.cam(f2,s),F.preset(f2,s)); e.close(); open(p,'w').write(T); open(q,'w').write(Q)
        k=np.zeros((1080,1920),bool); k[900:1070,1250:1800]=1; o=r.rgb; print(n,np.median(o[k],0)[::-1],flush=True); O.append(o[760:1070,1150:1750])
finally: open(p,'w').write(T); open(q,'w').write(Q)
cv2.imwrite(X+'f6/var.jpg',np.vstack([np.hstack(O[:4]),np.hstack(O[4:]+[O[0]*0]*(8-len(O)))]))
