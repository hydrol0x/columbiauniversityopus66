from facetri import loc,ray,np,C,tri
import toloc as T
def W(L): return np.round([T.XC-L[1],T.YC+L[0],L[2]+T.ZG],2)
def pl(n,u,v,z): c,r=ray(n,u,v); a,b=loc(c),loc(c+r); d=b-a; return W(a+d*(z-a[2])/d[2])
if __name__=='__main__':
    G=-.12
    print('near slab',[pl(12857,*q,G+.45).tolist() for q in ((64.8,285.8),(133.4,280.6),(201,358.8))])
    print('far slab',[pl(12857,*q,G+.45).tolist() for q in ((61,241.8),(96.9,241.8),(109.5,258.2),(61,260.5))])
    print('bench W',pl(12857,135.6,233.6,G+.45),pl(12797,152.8,247,G+.45),pl(12797,232.5,248.5,G+.45), 'from 12917', pl(12917,(1860-1717)/1.342,180+97/1.342,G+.45),pl(12917,(1958-1717)/1.342,180+93/1.342,G+.45))
    print('pot rim z .75: P1',[pl(12857,76,233.6,z).tolist() for z in (.45,.55,.65)],[pl(12917,30,252,z).tolist() for z in (.45,.55,.65)])
    f=lambda k: W(loc(tri(k)[0]))
    print('P1 tri rim centre', f([(12857,76,233.6),(12917,(1757-1717)/1.342,180+95/1.342)]), 'P2', f([(13036,547,180+(503-282)/1.342),(13396,320+405/1.342,180+(690-563)/1.342)]))
    # pedestal in world
    print('ped centre',W(np.array([0,.02,-.12])))
