"""Where the hair begins over a face: python3 hairline.py MODELS PICTURE...      MODELS: a folder with face_landmarker.task and selfie_multiclass_half.tflite (web/vision after tools/fetch_vision.sh); needs mediapipe, numpy, opencv.
For each picture seven heights along lines that go up from the brows, in units of the way from the bridge of the nose (point 168) to the chin (152), so photograph and drawing compare at any size and tilt:
left temple, half left, a little left, middle, a little right, half right, right temple (as seen in the picture; -.42, -.28, -.14, 0, .14, .28, .42 beside the middle, the same units). "-": no edge of hair is seen there (the picture ends, or a cap)."""
import sys, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as T
from mediapipe.tasks.python import vision as V
SIDE = (-.42, -.28, -.14, 0, .14, .28, .42)
def nets(models):
    b = lambda f: T.BaseOptions(model_asset_path=f'{models}/{f}')
    return V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=b('face_landmarker.task'), num_faces=1, min_face_detection_confidence=.3)), V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=b('selfie_multiclass_half.tflite'), output_category_mask=False, output_confidence_masks=True))
def points(n, a):
    """a: picture, BGR -> (seven heights, the landmarks in pixels) or None"""
    i = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a[..., ::-1])); r = n[0].detect(i); h, w = a.shape[:2]
    if not r.face_landmarks: return None
    p = np.array([[q.x * w, q.y * h] for q in r.face_landmarks[0]]); m = [np.asarray(x.numpy_view()).reshape(h, w) for x in n[1].segment(i).confidence_masks]; hair, skin = m[1], m[3]
    d = p[152] - p[168]; s = np.hypot(*d); u = d / s; v = np.array([-u[1], u[0]]); v = v if v[0] > 0 else -v; o = []
    for f in SIDE:
        c = p[168] + v * f * s; got = np.nan
        for k in np.arange(.22, 1.3, .004):
            x, y = np.round(c - u * k * s).astype(int)
            if not (0 <= x < w and 0 <= y < h): break
            if skin[y, x] < .5 and hair[y, x] > skin[y, x]: got = k; break
            if skin[y, x] < .5 and hair[y, x] < .3 and k > .4: break      # ground or a cap
        o.append(got)
    return np.array(o), p
if __name__ == '__main__':
    n = nets(sys.argv[1])
    for f in sys.argv[2:]: r = points(n, cv2.imread(f)); print(f.split('/')[-1], 'no face' if r is None else ' '.join('  - ' if np.isnan(x) else f'{x:.2f}' for x in r[0]))
