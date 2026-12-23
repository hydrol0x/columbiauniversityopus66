cd /tmp/claude-0/s/948675706019/scratchpad/uris4k_t
OMP_NUM_THREADS=1 python3 cf2.py 21 y1.npy 500 .5 > r21.txt 2>&1 &
OMP_NUM_THREADS=1 python3 cf2.py 22 y2.npy 500 .5 > r22.txt 2>&1
wait
