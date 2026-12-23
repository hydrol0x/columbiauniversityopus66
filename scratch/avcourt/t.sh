cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a0bfdba890d5ebb32; mkdir -p /tmp/avt1; df -h / | tail -1
echo "s overcast 95 60 48 0 0 60" | xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots - /tmp/avt1 --size 1280 720 --frames 2 2>&1 | tail -15; echo rc ${PIPESTATUS[1]}; rm -rf /tmp/avt1
