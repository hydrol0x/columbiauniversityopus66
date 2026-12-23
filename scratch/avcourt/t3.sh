cat $(which xvfb-run); ls -la $(which xvfb-run); ps aux | grep -i -E "xorg|xvfb|X " | grep -v grep | head; ls /etc/X11 | head; grep -l "Xorg\|:1" /*.sh /srv.py 2>/dev/null
