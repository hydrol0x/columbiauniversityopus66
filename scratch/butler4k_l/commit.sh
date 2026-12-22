# commit.sh "message": commit without the temporary mesh dump, then put the dump back
L=/tmp/claude-0/s/948675706019/scratchpad/butler4k_l; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4
cp src/b_butler.cpp $L/b_butler.with_dump.cpp; python3 - <<'P'
L='/tmp/claude-0/s/948675706019/scratchpad/butler4k_l/'; s=open('src/b_butler.cpp').read(); b=open(L+'bdump_block.txt').read(); assert s.count(b)==1; s=s.replace(b,b[b.index('dumped, static'):].split('\n',2)[-1] if False else ''); open('src/b_butler.cpp','w').write(s)
P
tail -5 src/b_butler.cpp | cut -c1-160; grep -c BDUMP src/b_butler.cpp
git checkout HEAD -- assets/world/caps.txt      # written by the --gaps tool only
git add -A src shaders tools assets/models assets/world; git status --short | grep -v "assets/models" | head -20
git commit -q -F - <<M
$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Fjy2mUfLM7nZf5imBHqjLw
M
git log --oneline -1; cp $L/b_butler.with_dump.cpp src/b_butler.cpp

cp $L/caps_mine.txt assets/world/caps.txt
