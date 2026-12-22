exec(open('/tmp/claude-0/s/948675706019/scratchpad/low4k/fit.py').read())
c=[73.78, 14.889, 47.792, 179.957, 2.541, 55.5, 0.059]
a=lambda x,y:(x+380,y+100); b=lambda x,y:(x+1500,y+100)
E=29.35; L=[('attic L edge',E,a(72,250)),('attic R edge',E,b(515,250)),('pil cap top L',E,a(47,450)),('capR',E,b(450,458)),('corner shaft R',E,b(505,600)),('string attic top L',E+.35,a(50,342)),('R',E+.35,b(520,345)),('crest top corner L',E+.5,a(45,150)),('R',E+.5,b(537,155)),
 ('2nd win foot',E-.7,b(395,610)),('2nd head',E-.7,b(395,490)),('drip',E-.45,b(400,705)),('1st head',E-.7,b(395,738)),('1st sill top',E-.6,b(395,890)),('sill bottom',E-.4,b(240,908)),('plinth top',E+.05,b(305,932)),('string top',E+.4,b(305,953)),('string bottom',E+.3,b(305,970)),('grille top',E+.3,b(220,990)),('grille foot',E+.3,b(220,1068)),('torus',E+.35,b(220,1075)),
 ('win L',E-.7,b(367,800)),('win R',E-.7,b(429,800)),('grille L',E+.3,b(183,1030)),('grille R',E+.3,b(255,1030)),('pil L',E,b(283,700)),('pil R',E,b(345,700)),('pil2 L',E,b(452,700)),('attic win L',E-.3,b(370,290)),('attic win R',E-.3,b(430,290)),('attic win top',E-.3,b(400,235)),('attic win foot',E-.3,b(400,336))]
import sys
P=[(E,-16.75,64.5),(E,16.75,64.5),(E+.35,-17.1,50.35),(E,2*3.638/2+3.638*1.5+0,57)]
q=[a(72,250),b(515,250)]
c2=fit([(E,-16.75,64.6),(E,16.75,64.6),(E+.5,-17.25,67.4),(E+.5,17.25,67.4),(E-.7,14.552-3.638*3.0,51.66),(E+.3,14.552-3.638,48.21)],[a(72,250),b(515,250),a(48,150),b(537,155),a(1185+0,882),b(220,1068)],c,free=(1,1,1,1,1,0,1))
for C in (c,c2):
    print()
    for n,pl,p in L: q=on(C,0,pl,[p])[0]; print(f'{n:20} y {q[1]:7.2f} z {q[2]:6.2f}',end='   ')
