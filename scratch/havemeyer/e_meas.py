from m import m
O={'e1':(2050,600,1.7),'e2':(2050,1400,1.5),'e3':(2050,2400,1.7)}
def M(s,name,x,y,off=0): o=O[s]; print(f'{name:34s}',*m('B','E',o[0]+x/o[2],o[1]+y/o[2],off))
M('e3','quoin right edge',224,700); M('e3','quoin L joint low',224,1108); M('e3','pier block top',236,1212); M('e3','cap top',100,1275); 
M('e3','1F nar outer TL',318,460); M('e3','1F nar outer R',661,473); M('e3','1F nar open TL',386,540); M('e3','1F nar open TR',585,547); M('e3','1F nar bottom',318,1228);
M('e3','1F nar meeting rail (rev)',386,900); 
M('e3','1F wide outer TL',727,402); M('e3','1F wide outer TR',1184,423); M('e3','1F wide open TL',832,556); M('e3','1F wide open TR',1093,569); M('e3','key top L',912,386); M('e3','key top R',1004,390);M('e3','key bot L',934,546);M('e3','key bot R',995,551); M('e3','v2 top L',866,396); M('e3','v2 top R',1053,404); M('e3','v1 L top',788,402); M('e3','v1 L bot',832,545); M('e3','block foot',727,1210)
for y in (597,698,800,903,1003,1106): M('e3','block joint',727,y)
M('e3','1F nar3 outer L',1255,498); M('e3','1F nar3 open L',1316,577)
M('e2','2F nar outer TL',283,888); M('e2','2F nar outer R',583,925); M('e2','2F nar open TL',343,963); M('e2','2F nar open TR',532,985); M('e2','2F nar open BL',343,1562); M('e2','2F sill bot',268,1590); M('e2','2F bracket bot',283,1638); M('e2','2F sill L',265,1565); M('e2','2F sill R',605,1587)
M('e2','2F br1 L',283,1610);M('e2','2F br1 R',348,1610);M('e2','2F br2 L',518,1630);M('e2','2F br2 R',583,1630)
M('e2','2F wide outer TL',667,922); M('e2','2F wide outer TR',1030,962); M('e2','2F wide open TL',732,1010); M('e2','2F wide open TR',950,1031); M('e2','2F wide BL',732,1590); M('e2','key TL',815,907); M('e2','key TR',895,912); M('e2','key BL',818,1018); M('e2','key BR',870,1023); M('e2','sill wide L',650,1592); M('e2','sill wide R',1053,1616)
M('e2','2F nar3 outer L',1110,980); M('e2','2F nar3 open TL',1161,1055); M('e2','2F nar3 open TR',1313,1072)
M('e2','3F nar open TL',343,57); M('e2','3F nar open TR',532,95); M('e2','3F nar BL',343,582); M('e2','3F sill bot',268,612); M('e1','3F nar outer TL',322,1333); M('e1','3F nar outer R',664,1385)
M('e2','3F wide open TL',732,125); M('e2','3F wide open TR',950,160); M('e2','3F wide BL',732,635); M('e2','3F wide outer TL',667,30); M('e1','hood L',712,1290,.35); M('e1','hood R',1240,1350,.35); M('e1','frieze L',755,1340); M('e1','frieze R',1162,1410); M('e1','hood top',735,1258,.3)
M('e1','belt lower mould bot',224,1245); M('e1','belt up bot (corner)',100,1040); M('e1','lower mould top at corner',30,1140);M('e1','lower mould bot at corner',30,1215)
M('e1','upper mould tip',20,950,.25); M('e1','upper mould under',20,1010,.1); M('e1','attic panel bottom',210,975); M('e1','panel top',210,498); M('e1','panel R',212,700); M('e1','panel L',30,700)
M('e1','attic win1 outer L',322,700); M('e1','attic win1 outer R',635,700); M('e1','attic open TL',376,583); M('e1','attic open TR',570,620); M('e1','attic open BL',376,1014); M('e1','attic outer top',335,505)
M('e1','oval L',789,880); M('e1','oval R',1105,920); M('e1','oval T',930,720); M('e1','oval B',985,1077); M('e1','oval in L',846,880); M('e1','oval in R',1038,900); M('e1','oval in T',915,782); M('e1','oval in B',960,1024); M('e1','sunk panel TL',682,680); M('e1','sunk panel TR',1205,790); 
M('e1','attic win3 outer L',1255,900); M('e1','attic win3 open TL',1303,785); M('e1','attic win3 open TR',1487,825); 
M('e1','dentil bot at corner',36,410,.2); M('e1','dentil top',36,370,.25); M('e1','corona bot',10,315,.55); M('e1','corona top/ovolo bot',10,240,.6); M('e1','copper bottom',10,220,.75)
M('e1','crest seg1',275,140,.7); M('e1','crest seg2',512,197,.7); M('e1','crest seg3',745,255,.7); M('e1','crest4',967,310,.7); M('e1','crest5',1185,362,.7); M('e1','crest6',1397,412,.7)
M('e1','copper low edge at 275',275,265,.7)
