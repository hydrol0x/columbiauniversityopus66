# MediaPipe: 478 points with depth, blend shapes, matrix; segmenters: hair, body skin, face skin, clothes, others
import mediapipe as mp, numpy as np, cv2, os
from mediapipe.tasks import python as T; from mediapipe.tasks.python import vision as V
A='/tmp/claude-0/s/108352178195/scratchpad/avatar/'
_l=_s=_h=None
def load():
    global _l,_s,_h
    if _l: return
    _l=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=T.BaseOptions(model_asset_path=A+'face_landmarker.task'),output_face_blendshapes=True,output_facial_transformation_matrixes=True,num_faces=1,min_face_detection_confidence=.2,min_face_presence_confidence=.2))
    _s=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=T.BaseOptions(model_asset_path=A+'selfie_multiclass_256x256.tflite'),output_confidence_masks=True,output_category_mask=False))
    _h=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=T.BaseOptions(model_asset_path=A+'hair_segmenter.tflite'),output_confidence_masks=True,output_category_mask=False))
def img(a): return mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(a))
def points(rgb):
    load(); r=_l.detect(img(rgb))
    if not r.face_landmarks: return None
    h,w=rgb.shape[:2]; p=np.array([[q.x*w,q.y*h,q.z*w] for q in r.face_landmarks[0]],np.float64)
    return p,{b.category_name:b.score for b in r.face_blendshapes[0]},np.array(r.facial_transformation_matrixes[0])
def masks(rgb):
    load(); h,w=rgb.shape[:2]
    m=np.stack([np.squeeze(c.numpy_view()).copy() for c in _s.segment(img(rgb)).confidence_masks],-1)      # background, hair, body, face, clothes, others
    k=np.squeeze(_h.segment(img(rgb)).confidence_masks[-1].numpy_view()).copy()
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC) if m.shape[:2]!=(h,w) else m, cv2.resize(k,(w,h)) if k.shape!=(h,w) else k
