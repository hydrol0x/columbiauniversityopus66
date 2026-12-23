#!/bin/bash
# build in my tree
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; $SLOT ninja -C build 2>&1 | grep -E "error|FAILED|Linking" | head
