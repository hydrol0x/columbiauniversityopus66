# video_match renders (remote): lines of film.py arguments in the file named first
while read -r l; do [ -n "$l" ] && python3 /tmp/claude-0/s/948675706019/scratchpad/film.py $l; done < $1
