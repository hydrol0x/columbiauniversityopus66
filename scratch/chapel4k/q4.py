from fit import *
import json
new=cam('oct23:1344'); 
# camera used for b3.jpg (refit without prior)
b3=[40.01,-3.363,48.49,3.026,12.899,39.084,-1.054]
def px3(u,z,d=4.55): return tuple(v.project(np.array([[65.65+d,8.80-u,z]]),b3[:5]+[b3[5],b3[6]])[0][0])
def R(u,z,d=0): p=on('oct23:1344',px3(u,z),0,65.65+d); return round(float(8.80-p[1]),3),round(float(p[2]),3)
print(new)
for n,(u,z,d) in dict(floor=(8.5,46.6,4.55),stone_top=(12.5,47.03,4.55),open_top=(8.5,51.43,4.75),arch_top=(8.5,51.56,4.4),vine_t=(8.5,51.86,4.4),outer_t=(8.5,52.0,4.4),letters=(8.5,52.17,4.45),corn_top=(8.5,53.02,3.93),corn_soff=(8.5,52.73,3.95),bed=(8.5,52.5,4.4),blk1=(12.5,51.97,4.55),blk2=(12.5,52.34,4.55),sold_b=(12.5,52.46,4.55),sold_t=(12.5,52.68,4.55),imp_b=(12.5,54.75,4.55),imp_t=(12.5,55.2,4.45),abac_t=(10.75,55.86,.10),abac_b=(10.75,55.69,.10),neck=(10.75,55.13,.22),soff_front=(9,55.86,.20),soff_back=(9,55.61,1.2),plinth_t=(10.8,46.61,.03),base_t=(10.8,46.95,.2),grille_t=(8.5,51.22,4.75),grille_b=(8.5,50.75,4.75),doortop=(8.0,50.45,4.75),boss=(7.55,51.7,4.4),jl=(7.7,50,4.4),jo=(7.4,50,4.4),op=(7.82,50,4.6)).items(): print(n,R(u,z,d))
