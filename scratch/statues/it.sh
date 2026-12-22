OMP_NUM_THREADS=1 nice python3 lab2.py ${1:-.010} && OMP_NUM_THREADS=1 nice ven/bin/python film.py fv1.jpg 3 ${2:-13096:300:85:220:190} ${3:-13336:300:125:240:150} 2>&1 | grep -i "error" 
