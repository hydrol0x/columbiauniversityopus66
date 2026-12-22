# pk.py OUT SEC.. : stack of enlarged undistorted frames, 2 per image row
import sys; from zoom import *
rows=[zoom(s,0,0,640,360,1.9,40) for s in sys.argv[2:]]
if len(rows)%2: rows.append(rows[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]),[1,92])
