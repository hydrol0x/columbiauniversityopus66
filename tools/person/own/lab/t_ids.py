from skin import *
for n in sys.argv[1].split():
    s=get(n); o=s.fit; X=np.einsum('nkj,nk->nj',s.V[lm().t] if hasattr(s,'V') else shape(o.ci,o.ce)[lm().t],lm().b); w=np.linalg.norm(X[234]-X[454])*1000; h=np.linalg.norm(X[10]-X[152])*1000; e=np.linalg.norm(X[33]-X[263])*1000; print(n,'id rms %.2f max %.1f first %s ex %.2f max %.1f dist %.2f f/w %.2f'%(np.sqrt((o.ci**2).mean()),np.abs(o.ci).max(),o.ci[:4].round(1).tolist(),np.sqrt((o.ce**2).mean()),np.abs(o.ce).max(),o.dist,o.cam.f/len(s.im)),'width %.0f height %.0f eyes %.0f mm'%(w,h,e))
