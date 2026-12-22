import tri; from tri import *
OFF.update({'t1':(3.2,520,1330,'C'),'t2':(3.2,2700,1250,'C'),'t3':(3.2,200,1650,'A'),'t4':(3.2,3000,1530,'A')})
E=lambda n,a,c: two('E '+n,('t3',*a),('t1',*c)); W=lambda n,a,c: two('W '+n,('t4',*a),('t2',*c))
E('front top outer corner',(293,316),(601,523)); E('return back outer',(607,147),(765,435)); E('return back inner',(741,140),(868,433)); E('inner corner top',(521,262),(748,492)); E('coping bottom corner',(293,332),(601,536)); E('joint 1 coping bottom',(713,317),(898,524)); E('return back inner foot?',(745,250),(876,487))
E('stub front outer top',(0,0),(940,357)) if 0 else None
W('front top outer corner',(1752,343),(1015,547)); W('return back outer',(1437,190),(890,467)); W('return back inner',(1293,193),(763,467)); W('inner corner',(1530,303),(880,527)); W('coping bot corner',(1752,370),(1017,563)); W('joint 1',(1322,376),(715,571)); W('joint 2',(886,387),(408,577)); W('joint3',(455,403),(103,585))
W('stub front outer top',(1130,60),(707,398)); W('stub front inner top',(1003,65),(607,403)); W('stub back inner top',(815,-0),(515,357)); W('stub front inner foot',(1003,285),(607,530))
W('drain NW',(255,247),(100,543))
