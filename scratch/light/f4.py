exec(open('/tmp/claude-0/s/948675706019/scratchpad/light/fit4.py').read())
g0=init(); allf=list(range(G0)); K=list(range(NK)); train=fs
def show(t,g,r,J): print(f'{t:26} cost {J:8.1f} med|r| {255*err(r,slice(None))[0]:.2f} mean {255*err(r,slice(None))[1]:.2f}  sat {g[NK]:.2f} haze {g[NK+1]:.2f} lamps {g[NK+2]:.2f} ao {g[NK+3]:.2f} veil '+' '.join('%.4f'%v for v in g[NK+4:]),flush=True)
g1=g0.copy(); g1[NK+1]=1; g1[NK+4:]=[.05*.6*2,.05*.6*2,.05*1.6]; ex=[NK+1,NK+2,NK+3,NK+4,NK+5,NK+6]
R=solve(train,[j for j in allf if j not in ex],g1); show('as now (veil .2, haze 1)',R[0],R[3],R[4]); 
g2=g1.copy(); g2[NK+4:]=0; g2[NK+1]=0; R=solve(train,[j for j in allf if j not in ex],g2); show('no veil no haze',*[R[i] for i in(0,3,4)])
R=solve(train,[j for j in allf if j not in (NK+2,NK+3,NK+4,NK+5,NK+6)],R[0],E0=R[1],C0=R[2]); show('haze free',*[R[i] for i in(0,3,4)])
g3=R[0].copy(); g3[NK+4:]=.01; R=solve(train,[j for j in allf if j not in (NK+2,NK+3)],g3,E0=R[1],C0=R[2]); show('haze, veil free',*[R[i] for i in(0,3,4)])
R=solve(train,allf,R[0],E0=R[1],C0=R[2]); show('all free',*[R[i] for i in(0,3,4)])
g=R[0]; v=np.cumsum(np.r_[g[0],np.exp(g[1:NK])]); print('curve EV:code',' '.join(f'{X0+i:.0f}:{255*v[i]:.0f}' for i in range(NK)))
np.savez(S+'f4.npz',g=g,E=R[1],C=R[2],fs=fs,cs=cs)
print('class multipliers'); 
for i,c in enumerate(cs): print(f'{names[c]:12} n {np.sum(ci==i):5d}  '+' '.join('%.2f'%q for q in np.exp(R[2][i])))
