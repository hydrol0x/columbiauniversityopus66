df -h / /tmp | cat; ls /tmp/.X11-unix | wc -l; ls /tmp/.X*-lock 2>/dev/null | wc -l; nvidia-smi --query-gpu=memory.used,memory.total --format=csv | cat; ps aux | grep -c "[X]vfb"
xvfb-run -a -e /tmp/xe.txt sh -c 'echo display $DISPLAY'; cat /tmp/xe.txt | tail -5
# morningside
