from m import *
Y=-120.66
print('plinth N face corners (y=-120.66)', top(96,527,262,y=Y), top(96,572,262,y=Y), 'plinth top', top(96,565,215,y=Y), top(96,527,215,y=Y))
Y=-120.86
print('shaft N face', top(96,525,180,y=Y), top(96,558,180,y=Y), 'cap underside', top(96,556,103,y=Y),top(96,515,103,y=-120.6))
print('wall: rail top/bot, entabl top/bottom at u=600', [top(96,600,v,y=-121.0) for v in (118,122,137,158,262)], [top(96,600,v,y=-121.4) for v in (118,122,137,158,262)])
print('ground N pier foot by z', ground((96,527,262),41.4), ground((96,572,262),41.4), ground((96,527,262),41.6))
print('S pier: E face corner', top(96,496,180,y=-125.6), top(96,508,180,y=-125.6), 'plinth', top(96,492,240,y=-125.44),top(96,513,240,y=-125.44), 'cap', top(96,491,130,y=-125.4))
print('edges low wall pier', [ground((96,u,v),41.4) for u,v in ((345,257),(293,252),(65,240))], [top(96,u,v,y=-120.1) for u,v in ((345,225),(290,225),(290,232),(65,221),(65,240),(345,257))])
