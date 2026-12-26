import struct,sys,numpy as np,zlib,os
D=np.dtype([('p','<f4',3),('n','<u4'),('t','<u4'),('uv','<u2',2),('b','u1',4),('w','u1',4),('x','u1',4)])
def raw(path):
    b=open(path,'rb').read()
    return b
if __name__=='__main__':
    b=raw(sys.argv[1]); print(len(b),b[:16])
