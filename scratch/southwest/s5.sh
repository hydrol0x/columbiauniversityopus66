. /tmp/claude-0/s/948675706019/scratchpad/southwest/e.sh
$SLOT python3 tools/cook_world.py $SP/raw assets/world > $A/cook.log 2>&1
$SLOT python3 tools/video_match.py solve $A/s5.jpg "96 -43.8 -105.6 -75 7" "1878 -49.5 -149.3 75.4 5" "1882 -50.1 -144 101.8 2" "1846 -48.9 -191.8 103 -1" "1864 -49.6 -167.6 83 3" "1880 -49.9 -147.2 156.6 6" "1900 -70 -143.6 171 8" "1908 -78 -145 200 8" > $A/s5.log 2>&1
