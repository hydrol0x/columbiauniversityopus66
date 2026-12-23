#!/bin/bash
# mg.sh BRANCH: merge; generated world files: keep ours (cooked again later); print what is left
S=/tmp/claude-0/s/948675706019/scratchpad; bash $S/mshow.sh worktree-agent-$1 ${2:-500}
for f in $(git diff --name-only --diff-filter=U | grep -E "^assets/(world|light)/"); do git checkout -q --ours $f && git add $f; done
if [ -z "$(git diff --name-only --diff-filter=U)" ]; then git rev-parse -q --verify MERGE_HEAD >/dev/null && git commit -qm "Merge branch worktree-agent-${1:0:4} into mrg

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Fjy2mUfLM7nZf5imBHqjLw"; echo "merged: $(git log --oneline -1)"; else echo LEFT; git diff --name-only --diff-filter=U; fi
