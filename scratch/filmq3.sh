S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66; g(){ grep --line-buffered -v -i scatter; }; sleep $1
case $2 in
feb21|kid|oct23) [ $2 = oct23 ] && { $S/r --r-film python3 $S/locate.py lens oct23 2>&1 | g > $S/lens_oct23.log; exit; }
 $S/r --r-light python3 $S/locate.py find $2 10 2>&1 | g > $S/find_$2.log; $S/r --r-light python3 $S/filmcam.py track $2 7 2>&1 | g > $S/track_$2.log;;
drone1) $S/r --r-light python3 $S/filmcam.py track drone1 6 air 2>&1 | g > $S/track_drone1.log;;
drone2) $S/r --r-film python3 $S/locate.py air drone2 8 2>&1 | g > $S/lens_drone2.log; $S/r --r-light python3 $S/locate.py seed drone2 2>&1 | g > $S/seed_drone2.log; $S/r --r-light python3 $S/filmcam.py track drone2 6 air 2>&1 | g > $S/track_drone2.log;;
esac
