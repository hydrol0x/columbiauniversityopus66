#!/bin/bash
# slot with another try when somebody's file changed under the copy
for k in 1 2 3 4 5; do /tmp/claude-0/s/948675706019/scratchpad/slot "$@" > /tmp/sky_rt.$$ 2>&1; c=$?; grep -q "files changed while sending" /tmp/sky_rt.$$ && { sleep 4; continue; }; break; done; cat /tmp/sky_rt.$$; rm -f /tmp/sky_rt.$$; exit $c
