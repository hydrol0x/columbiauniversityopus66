# video_match.py runs here: how much room is left on the render machine
import subprocess; print(subprocess.run("df -h / /tmp | cat; du -sh /tmp/claude-0/s/948675706019/scratchpad/st /tmp/claude-0/s/948675706019/scratchpad/statues /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0 2>/dev/null",shell=True,capture_output=True,text=True).stdout)
