from pj import *
K=json.load(open('poses_ba.json')); g=lambda r:(((r/255.)**.6)*255).astype(np.uint8)
r=rect(pic(152),K['152b'],(55.08,-244.24),np.radians(-90.2),18,60,86,40); cv2.imwrite('R_152w.jpg',grid(g(r),40,86,1))
