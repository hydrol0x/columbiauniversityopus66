import sys; sys.path.insert(0,'py'); from view import *; import lab
c=list(P['1862']); g=c[2]-1.5; cam=[c[0],c[1],g+1.5,95,-42,55,0]; out=[]
def go(name,ed=lambda s:s,mod=None):
    o=lab.shader; lab.shader=lambda f,d=0:(ed(o(f,d)) if d==0 and f=='gbuffer.frag' else o(f,d)); L=mk(); lab.shader=o; L.ev=.45
    if mod: mod(L)
    a=L.shot(cam,[],1280,720,n=8,tri=TT)[420:640,700:1020]; a=cv2.resize(a,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_NEAREST); cv2.putText(a,name,(5,20),0,.6,(0,255,255),2); out.append(a)
go('base')
go('no pom',lambda s:s.replace('if (disp > 0. && dist <','if (disp > 9. && dist <'))
go('no normal',lambda s:s.replace('nn.xy = (nt.xy * 2. - 1.) * PM * m1.w;','nn.xy = vec2(0);'))
go('lod',lambda s:s.replace('vec4 c = textureGrad(uAlb, vec3(st, m0.w), gx, gy);','vec4 c = textureLod(uAlb, vec3(st, m0.w), .5 * log2(max(max(dot(gx, gx), dot(gy, gy)) * 4194304., 1.)));'))
cv2.imwrite('dots.png',np.vstack([np.hstack(out[:2]),np.hstack(out[2:4])]))
