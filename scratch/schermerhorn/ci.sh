#!/bin/bash
# ci.sh "subject" files...
m="$1"; shift; git add -- "$@" && git commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Fjy2mUfLM7nZf5imBHqjLw" && git log --oneline | head -1
