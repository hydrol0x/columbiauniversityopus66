. /tmp/claude-0/s/948675706019/scratchpad/southwest/e.sh
$SLOT ninja -C build 2>&1 | grep -E "error|Linking"
$SLOT python3 tools/cook_world.py $SP/raw assets/world > $A/cook6.log 2>&1; tail -1 $A/cook6.log
$SLOT ./build/morningside --walk tests/walks.txt > $A/walk.log 2>&1; grep -E "FAIL|walk test" $A/walk.log
$SLOT python3 tools/video_match.py solve $A/s9.jpg "1308 46.2 -115.9 -131.1 6.5" "2012 -82.5 -191.5 86.3 7.7" "2010 -85.2 -192 21.7 8.3" "1972 -93.3 -183.4 16.3 12.4" "100 -43.3 -105.9 -66.5 6.8" "1868 -49.7 -160 85 2" "1916 -82.6 -147.1 164.9 10.7" "1884 -53 -143 130 3" "1896 -65.5 -143.2 165 5" "1846 -49.3 -190.5 102 -2" > $A/s9.log 2>&1
