#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/env.sh
exec /tmp/claude-0/s/948675706019/scratchpad/slot timeout 500 python3 /tmp/claude-0/s/948675706019/scratchpad/mathhall/look.py "$@"
