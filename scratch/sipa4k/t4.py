from tri import *
print('dish now',proj(C[984],(163,30.2,91.8)),'corner coping',proj(C[984],(160.1,27.3,91.05)),proj(C[984],(160.1,45.3,91.05)),'pent',proj(C[984],(164.6,28.3,97.45)),proj(C[984],(164.6,43.9,97.45)))
for y in (30,33,36,39,42): print(y,proj(C[984],(162.5,y,91.6)).round())
print('white box',[ (x,proj(C[984],(x,27.9,z)).round(),proj(C[1010],(x,27.9,z)).round()) for x,z in ((168,92),(170,92),(172,92))])
