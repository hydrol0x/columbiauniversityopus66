#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/mudd/env.sh
$SLOT python3 tools/video_match.py solve "$@"
