head -20 $(which xvfb-run); ps aux | grep -i "xorg\|X :\|xinit" | grep -v grep | head; tail -5 /var/log/Xorg.1.log 2>/dev/null
# morningside
