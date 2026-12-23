#!/bin/bash
# morningside display check
date; ls /tmp/.X11-unix; ls /opt/bin | head -20; which Xvfb Xorg; cat /proc/net/unix | grep -c X1$
