# video_match
import sys,os; print(sys.version); 
for m in 'onnxruntime cv2 numpy shapely pyclipper fontTools PIL'.split():
    try: print(m,__import__(m).__version__)
    except Exception as e: print(m,'no',e)
print(os.cpu_count(), os.path.exists('/tmp/claude-0/s/948675706019/scratchpad/refvid/kid/f_0001.jpg'))
