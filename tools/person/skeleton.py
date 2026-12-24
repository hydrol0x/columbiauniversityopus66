"""The bones of the walker: the 53-bone game rig of MakeHuman's data (CC0) with the fingers drawn together, twist bones in the arms and a few bones that swing. Order = order in the file and on the card."""
import numpy as np
S = 'lr'
BONES = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'] + [b + '_' + s for s in S for b in ('clavicle', 'upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand', 'thumb_01', 'thumb_02', 'index_01', 'index_02', 'finger_01', 'finger_02')] + [b + '_' + s for s in S for b in ('thigh', 'calf', 'foot', 'ball')] + ['eye_l', 'eye_r', 'bag', 'hair', 'coat_f', 'coat_b']      # 44
ID = {b: i for i, b in enumerate(BONES)}
def parent(b):
    n, s = (b[:-2], b[-2:]) if b[-2:] in ('_l', '_r') else (b, '')
    p = {'pelvis': None, 'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02', 'neck_01': 'spine_03', 'head': 'neck_01', 'clavicle': 'spine_03', 'upperarm': 'clavicle_', 'upperarm_twist': 'upperarm_', 'lowerarm': 'upperarm_', 'lowerarm_twist': 'lowerarm_', 'hand': 'lowerarm_', 'thumb_01': 'hand_', 'thumb_02': 'thumb_01_', 'index_01': 'hand_', 'index_02': 'index_01_', 'finger_01': 'hand_', 'finger_02': 'finger_01_', 'thigh': 'pelvis', 'calf': 'thigh_', 'foot': 'calf_', 'ball': 'foot_', 'eye': 'head', 'bag': 'spine_03', 'hair': 'head', 'coat_f': 'pelvis', 'coat_b': 'pelvis'}[n]
    return p + s[1:] if p and p.endswith('_') else p
PARENT = [ID[parent(b)] if parent(b) else -1 for b in BONES]
def reduce(names, head, w, v, eye):
    """heads and weights of the game rig -> ours. v: the points the weights belong to (for the twist bones, which take over along the arm)"""
    src = {n: i for i, n in enumerate(names)}; H = np.zeros((len(BONES), 3)); W = np.zeros((len(w), len(BONES)), np.float32)
    def give(b, *f): H[ID[b]] = np.mean([head[src[x]] for x in f], 0); W[:, ID[b]] += sum(w[:, src[x]] for x in f)
    for b in BONES[:6]: give(b, b)
    for s in ('_l', '_r'):
        for b in ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball'): give(b + s, b + s)
        give('thumb_01' + s, 'thumb_01' + s); give('thumb_02' + s, 'thumb_02' + s); W[:, ID['thumb_02' + s]] += w[:, src['thumb_03' + s]]; give('index_01' + s, 'index_01' + s); give('index_02' + s, 'index_02' + s); W[:, ID['index_02' + s]] += w[:, src['index_03' + s]]
        give('finger_01' + s, *[f + '_01' + s for f in ('middle', 'ring', 'pinky')]); give('finger_02' + s, *[f + '_02' + s for f in ('middle', 'ring', 'pinky')]); W[:, ID['finger_02' + s]] += sum(w[:, src[f + '_03' + s]] for f in ('middle', 'ring', 'pinky'))
        for a, z in (('upperarm', 'lowerarm'), ('lowerarm', 'hand')):
            p, q = H[ID[a + s]], H[ID[z + s]]; H[ID[a + '_twist' + s]] = (p + q) / 2; t = ((v - p) @ (q - p) / ((q - p) @ (q - p))).clip(0, 1); t = ((t - .15) / .7).clip(0, 1); W[:, ID[a + '_twist' + s]] = W[:, ID[a + s]] * t; W[:, ID[a + s]] *= 1 - t
    H[ID['eye_l']], H[ID['eye_r']] = eye; H[ID['bag']] = H[ID['spine_03']] + [-.10, 0, .20]; H[ID['hair']] = H[ID['head']] + [-.05, 0, .1]; H[ID['coat_f']] = H[ID['pelvis']] + [.06, 0, .05]; H[ID['coat_b']] = H[ID['pelvis']] + [-.06, 0, .05]
    return H, W
def four(w):
    """the four strongest of each point, as bytes that add up to 255"""
    i = np.argsort(-w, 1)[:, :4]; a = np.take_along_axis(w, i, 1); a = a / np.maximum(a.sum(1, keepdims=True), 1e-9); b = np.round(a * 255).astype(int); b[:, 0] += 255 - b.sum(1); return i.astype(np.uint8), b.astype(np.uint8)
