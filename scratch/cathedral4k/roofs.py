from PIL import Image; import numpy as np
C='/tmp/claude-0/s/948675706019/scratchpad/cathedral4k/'
P=Image.open(C+'m/ortho.jpg').convert('RGB'); s=2120/1500
def op(x,y): return (85+(x-150)*5.665)*s,(226-(y+400)*5.665)*s
R=Image.open(C+'r13/o1.jpg').convert('RGB'); f=600/np.tan(np.radians(18.5))
def rp(x,y,z=40): k=f/(400-z); return 700+(x-255)*k,600-(y+470)*k
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def m(I,p,r): 
    x,y=map(int,p); a=np.asarray(I.crop((x-r,y-r,x+r+1,y+r+1)))/255.; return lin(a).reshape(-1,3).mean(0)
for n,x,y,z in (('nave S slope',215,-436,88),('choir S slope',300,-440,80),('dome',262,-420,95),('Synod S slope',195,-569,55),('School S slope',345,-476,58),('School wing E',341,-495,58),('Cath House E slope',285,-515,58),('Diocesan',252,-566,55),('drive',200,-545,37),('Town roof W',264,-470,52),('small S roof choir',305,-458,55),('chapel S',320,-452,55),('court',205,-456,38),('barrel',268,-392,60)):
    a=m(P,op(x,y),6); b=m(R,rp(x,y,z),5); print('%-20s photo %s  ours %s'%(n,a.round(3),b.round(3)))
o=Image.new('RGB',(2000,1240+857)); o.paste(R.resize((1000,857)),(0,0)); o.paste(P.crop((40,0,2120,1783)).resize((1000,857)),(1000,0))
for i in range(4): o.paste(Image.open(C+'r13/p%d.jpg'%(i+1)),((i%2)*1000,857+(i//2)*620))
o.save(C+'tmp_y.jpg')
