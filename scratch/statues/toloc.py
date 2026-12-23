"""lion local frame: x = left flank (+y world, north), y = -forward (forward is +x world east), z above the pavement; origin under the middle of the pedestal"""
import numpy as np
z=np.load('fr_sim.npz'); s,R,tt=float(z['s']),z['R'],z['t']; t=np.load('fr_top.npz'); off=np.load('fr_off.npy')
def lev2world(L): return s*((L+off)@t['R'])@R.T+tt
def dir2world(N): return (N@t['R'])@R.T
XC,YC,ZG,YAW=-48.65,61.40,46.30,0.
def w2l(W,vec=False): 
    W=W-(0 if vec else np.array([XC,YC,ZG])); c,s_=np.cos(YAW),np.sin(YAW); x,y=W[:,0]*c+W[:,1]*s_,-W[:,0]*s_+W[:,1]*c; return np.stack([y,-x,W[:,2]],1)
