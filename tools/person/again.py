"""Holds one arm of clips_people.bin anew without the recordings it was made from: the body of the clip stays, the arm goes where hold() of crowd_clips.py puts it.
again.py bound.npz clips_people.bin NAME "wrist" "elbow" "fingers" "palm" curl [clavicle]      # points and directions as three numbers"""
import struct, sys, numpy as np
import motion as M, crowd_clips as C
def clips(path):
    d = open(path, 'rb').read(); n, bones = struct.unpack_from('<HH', d, 4); p, out = 8, []
    for _ in range(n):
        l = d[p]; name = d[p + 1:p + 1 + l].decode(); p += 1 + l; loop, k, sec, v, L, duty = struct.unpack_from('<BHffff', d, p); p += 19; hip = np.frombuffer(d, '<f4', k * 3, p).reshape(k, 3); p += k * 12; q = np.frombuffer(d, '<i2', k * bones * 4, p).reshape(k, bones, 4) / 32767; p += k * bones * 8
        out.append(dict(name=name, q=q, p=hip, v=v, L=L, sec=sec, duty=duty, loop=loop))
    return out
if __name__ == '__main__':
    M.rig = M.Rig(sys.argv[1]); path, name = sys.argv[2:4]; w, e, f, palm = (tuple(map(float, a.split())) for a in sys.argv[4:8]); curl = float(sys.argv[8]); clav = tuple(map(float, sys.argv[9].split())) if len(sys.argv) > 9 else (0, 0)
    all_ = clips(path); i = [c['name'] for c in all_].index(name); c = all_[i]; G = np.stack([M.fkc(c, k)[1] for k in range(len(c['q']))]); new = C.hold(name, dict(G=G, pel=np.array(c['p'], float), sec=c['sec']), w, e, f, palm, curl, clav)
    for q in (c, new): P, g = M.fkc(q, 0); h = M.ID['hand_r']; print(np.round(P[h], 3), 'fingers', np.round(g[h] @ (M.rig.H[M.ID['finger_01_r']] - M.rig.H[h]), 3), 'elbow', np.round(P[M.ID['lowerarm_r']], 3), 'head', np.round(P[M.ID['head']], 3))
    all_[i] = new; M.write(path + '.new', all_); import os; os.replace(path + '.new', path)
