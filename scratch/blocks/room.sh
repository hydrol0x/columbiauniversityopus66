#!/bin/bash
# room.sh CMD...: on the rented machine, wait (at most 4 minutes) until the card has 2.5 GB free, then run CMD (morningside / film.py)
for k in $(seq 48); do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null | head -1); [ -z "$f" ] && break; [ "$f" -gt 2500 ] && break; sleep 5; done
echo "card free: $f MB after $k tries"; exec "$@"
