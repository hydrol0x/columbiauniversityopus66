from meas import q,N,M
a=q(750,240,0,7,('y',N))
for t,x,y,p in [('central outer R edge',705,840,0),('central outer L',345,840,0),('arch outer top',580,450,0),('arch inner top edge (soffit front)',570,505,0),('arch window L (inner jamb/frame)',440,840,-.4),('arch window frame top',600,600,-.4),('transom',560,830,-.4),('mid bar',560,1150,-.4),('window bottom',560,1470,-.4),
 ('blind outer R',915,700,0),('blind inner step R',1035,560,-.2),('panel R edge',1050,900,-.4),('blind outer top',1330,90,0),('blind 2nd top',1290,185,0),('panel top',1290,310,-.4),('medal top',1235,365,-.4),('medal bot',1235,525,-.4),('medal L',1170,440,-.4),('medal R',1300,440,-.4),('tablet BL',1110,725,-.4),('tablet TR',1355,580,-.4),('tablet BR',1355,665,-.4),('slot',1250,755,-.4),('soldier',1200,1370,-.4),
 ('lintel L top',705,725,0),('lintel R top',890,675,0),('lintel L bot',715,820,0),('lintel Rb',895,770,0),('narrow L',745,1200,-.35),('narrow R jamb',890,1200,0),('narrow jamb L',705,1200,0),('narrow bottom',800,1470,-.35),('meeting rail',800,1150,-.35),
 ('plinth top',1500,1540,.05),('ledge top',1200,1720,.12),('ledge bottom',1200,1760,.12),('course',900,1510,.05)]: a(t,x,y,p)
