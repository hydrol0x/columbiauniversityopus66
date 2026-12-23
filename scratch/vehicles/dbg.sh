cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99; V=/tmp/claude-0/s/948675706019/scratchpad/vehicles
r() { xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $V/$1/list.txt $V/$1 --size 960 540 --frames 8 > $V/$1/log.txt 2>&1; }
sed -i 's/    o = vec4(min(col \* F/    col *= 0.; o = vec4(min(col * F/; s/ : 1.); o = vec4(min(col \* F/ : 1.); col *= 0.; o = vec4(min(col * F/' shaders/mirror.frag; r t2a
cp $V/mirror.bak shaders/mirror.frag; sed -i 's/if (!pane) col += env \* spec/if (false) col += env * spec/' shaders/light.frag; r t2b
sed -i 's/ : 1.); o = vec4(min(col \* F/ : 1.); col *= 0.; o = vec4(min(col * F/' shaders/mirror.frag; r t2c
cp $V/mirror.bak shaders/mirror.frag; cp $V/light.bak shaders/light.frag
