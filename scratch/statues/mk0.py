# starting similarity for the lion clip: rotation and place from simfit with the scale set by the walker's eye height
import numpy as np
z=np.load('fr_sim.npz'); np.savez('fr_sim0.npz',s=z['s'],R=z['R'],t=z['t'])
