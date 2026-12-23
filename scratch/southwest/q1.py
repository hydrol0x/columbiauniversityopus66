from m import *
G=lambda s,u,v,z=40.77: ground((s,u,v),z)[:2]
print('1876 border W edge',[G(1876,u,v) for u,v in((143,358),(232,232),(200,268))],'E edge',[G(1876,u,v) for u,v in((158,358),(243,232),(215,268))])
print('cross line',[G(1876,u,v) for u,v in((232,251),(300,250),(420,247))],'slab',[G(1876,u,v) for u,v in((347,232),(388,232),(395,237),(355,237))])
print('L hedge near end E foot',G(1876,145,330),'end',G(1876,140,250), 'second hedge end foot E',G(1876,207,254),'W foot near', G(1876,145,254),'far E',G(1876,211,252))
print('second hedge top at E end',h(1876,205,212,G(1876,207,254)))
print('R hedge foot',[G(1876,u,v) for u,v in((455,254),(440,248),(428,247))], 'bin', G(1876,433,242))
print('burlap foot',[G(1876,u,v) for u,v in((212,228),(262,227))])
p=(-54.3,0)
print('pole at y -143.4', top(1876,133,210,y=-143.4), 'meet', meet((1876,136,180),(1880,505,200)))
print('1880 hedge foot',[G(1880,u,v) for u,v in((130,352),)])
print('lamp',top(1876,248,196,y=-137))
