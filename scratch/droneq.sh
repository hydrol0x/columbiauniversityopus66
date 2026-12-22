S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66; g(){ grep --line-buffered -v -i scatter; }
$S/r --r-light python3 $S/locate.py seed drone1 2>&1 | g > $S/seed_drone1.log; $S/r --r-light python3 $S/filmcam.py track drone1 5 air 2>&1 | g > $S/track_drone1.log
until grep -q placed $S/lens_drone2.log; do sleep 5; done
$S/r --r-light python3 $S/locate.py seed drone2 2>&1 | g > $S/seed_drone2.log; $S/r --r-light python3 $S/filmcam.py track drone2 5 air 2>&1 | g > $S/track_drone2.log
