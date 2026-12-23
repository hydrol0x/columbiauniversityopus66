# build, then the whole bake: overcast with the sky seen by every point (gi), and the parts for the free clock, side by side
cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; ninja -C build 2>&1 | grep -E "error:|FAILED" | head -5
NOOPEN=1 ./build/morningside --bake gi > /tmp/b_gi.log 2>&1 & ./build/morningside --bake basis > /tmp/b_ba.log 2>&1 & wait
grep -E "spots|bounce|gi0|gi1|sun[01]|broken|open sky" /tmp/b_gi.log /tmp/b_ba.log; ls -la --time-style=+%H:%M assets/light | awk '{print $5,$6,$7}'
