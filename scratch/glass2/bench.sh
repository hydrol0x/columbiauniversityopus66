cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a769e9501d16d1a15; cmake -S . -B build > /dev/null; ninja -C build 2>&1 | grep -E 'error|undefined|Linking' | head -5
mkdir -p /tmp/gl2b; for i in 1 2 3; do QUICK=60 xvfb-run -a -s '-screen 0 1920x1080x24' ./build/morningside --bench --tex 1024 --size 1920 1080 2>&1 | grep -E "NoCo|Low Plaza|Broadway|GPU ms|picture"; done
