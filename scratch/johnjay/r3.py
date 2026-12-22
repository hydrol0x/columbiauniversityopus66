from pj import *
K=json.load(open('poses_ba.json')); yaw=np.radians(179.8)
g=lambda r:(((r/255.)**.7)*255).astype(np.uint8)
r=rect(pic(1528),K['1528'],(98.3,-237.45),yaw,44,38,53,34); a=grid(g(r),34,53,1)
r=rect(pic(1528),K['1528'],(98.3,-233.47),yaw,44,38,53,34); b=grid(g(r),34,53,1)
cv2.imwrite('R_1528b.jpg',np.vstack([a,b]))
