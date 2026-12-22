# two contact sheets stacked, half size
import cv2,sys,numpy as np
a=[cv2.imread('sh/'+f+'.jpg') for f in sys.argv[2:]]
cv2.imwrite(sys.argv[1],np.vstack(a))
