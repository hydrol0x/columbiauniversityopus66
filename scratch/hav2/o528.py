import sys; sys.argv=['x']; import ort,cv2,numpy as np
ort.CAM['tour:528']=[-36.77710925390964, 143.95659149321816, 47.495956872855906, 208.37377107368826, 15.910231590828005, 55.5, 0.02499958260859789]
O='/tmp/claude-0/s/948675706019/scratchpad/hav2/c/'
if __name__=='__main__':
    ort.ort('tour:528','x',-54.78,100,123.5,46.5,69,mm=13,out=O+'e528.jpg'); ort.ort('tour:528','y',123.03,-54,-78,46.5,69,mm=13,out=O+'n528.jpg')
