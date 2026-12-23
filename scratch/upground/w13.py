from w8 import *
def F(x,y,row,s=1): return (x*3840/812,(y-row)*3840/812)
R=lambda f,t,p:(lambda c,d:(np.array(c[:3],float),d/np.linalg.norm(d)))(*dray(f,t,*p))
def onz(r,z): o,d=r; t=(z-o[2])/d[2]; return (o+d*t).round(2)[:2]
def off(U): return U
# sheet cells: 812 wide = 3840 px ; rows 457 px high
for n,a,b in [('board L post foot',(709,755,457),(667,1262,914)),('board R post',(742,765,457),(722,1272,914)),('board top',(738,673,457),(720,1107,914)),('film corner bottom',(560,840,457),(462,1355,914)),('film corner top',(556,768,457),(455,1240,914)),('far hedge near corner bottom',(540,785,457),(360,1262,914)),('far hedge left end',(425,748,457),(278,1195,914))]:
    r1,r2=R('feb21','344',F(*a)),R('feb21','346',F(*b)); print(n,tri([r1,r2]),onz(r1,46.2),onz(r2,46.2))
