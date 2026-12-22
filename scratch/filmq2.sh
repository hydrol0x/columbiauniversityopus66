S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66; g(){ grep --line-buffered -v -i scatter; }
( while pgrep -f "locate.py find feb21" > /dev/null; do sleep 3; done; $S/r --r-light python3 $S/filmcam.py track feb21 7 2>&1 | g > $S/track_feb21.log ) &
( $S/r --r-light python3 $S/locate.py find kid 10 2>&1 | g > $S/find_kid.log; $S/r --r-light python3 $S/filmcam.py track kid 7 2>&1 | g > $S/track_kid.log ) &
( while pgrep -f "locate.py air drone2" > /dev/null; do sleep 3; done; $S/r --r-film python3 $S/locate.py lens oct23 2>&1 | g > $S/lens_oct23.log ) &
wait
