#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; timeout 300 $S/slot ninja -C build 2>&1 | grep -E "error|FAILED|Linking|warning: unused|ninja: (err|no)" | head -20
