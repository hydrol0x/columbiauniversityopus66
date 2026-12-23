from env import W,loc,ray,np,C,tri,pl
f=lambda k: (W(loc(tri(k)[0])),tri(k)[1])
print('neck', f([(12857,68,187),(12917,95.8,192.5),(13036,439,285)]),f([(12857,68,187),(13036,439,285)]))
print('right ext', f([(12857,81.5,204),(12917,108.3,211.7),(13036,450.8,298)])); print('left ext', f([(12857,49.5,207),(12917,75,212),(13036,423.3,305)]))
def atx(n,u,v,X): c,r=ray(n,u,v); a,b=W(loc(c)),W(loc(c+r)); return np.round(a+(b-a)*(X-a[0])/(b-a)[0],2) if abs((b-a)[0])>1e-3 else None
def ax(n,u,v,X):
    c,r=ray(n,u,v); l=lambda q: (lambda L: np.array([ -48.65-L[1],61.40+L[0],L[2]+46.30]))(loc(q)); a,b=l(c),l(c+r*30); return np.round(a+(b-a)*(X-a[0])/(b-a)[0],2)
for X in (-67,-69,-71): print(X,'neck',ax(12857,68,187,X),ax(13036,439,285,X),'R',ax(12857,81.5,204,X),ax(13036,450.8,298,X),'L',ax(12857,49.5,207,X),ax(13036,423.3,305,X),'base',ax(13036,430,315,X))
