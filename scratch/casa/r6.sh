cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad1018e41f4bad21f
python3 - <<'P'
p='src/b_casa.cpp'; s=open(p).read(); s=s.replace("if (!b) return; b->hero = true; parts(w);","if (!b) return; b->hero = true; size_t n0 = w.st.i.size(); parts(w);").replace("roof(w); w.st.frame({0, 0, 0}); w.st.tint = {};\n}\nstatic Own","roof(w); w.st.frame({0, 0, 0}); w.st.tint = {}; fprintf(stderr, \"CASA static %zu\\n\", (w.st.i.size() - n0) / 3);\n}\nstatic Own"); open(p,'w').write(s)
P
ninja -C build 2>&1 | grep -E "error|FAILED|Linking"
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt 2>&1 | grep -E "CASA|FAIL|passed|failed"
cp /tmp/claude-0/s/948675706019/scratchpad/casa/b_casa.final src/b_casa.cpp
ninja -C build 2>&1 | grep -E "error|FAILED|Linking"
python3 tools/video_match.py rank /tmp/claude-0/s/948675706019/scratchpad/casa/rk4 944 960 1010 1134 1136 1148
python3 tools/video_match.py big /tmp/claude-0/s/948675706019/scratchpad/casa/big960.jpg 960
python3 tools/video_match.py big /tmp/claude-0/s/948675706019/scratchpad/casa/big1136.jpg 1136
