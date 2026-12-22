S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66; . $S/env.sh; export POSES=$S/poses_pool.json
python3 tools/video_match.py solve $S/sv1.jpg "48 -108 -104.5 0 8" "60 -90 -104.5 -5 8" "72 -66 -104.5 0 6" "84 -44 -104 25 6" "108 -30 -103 20 6" "120 -10 -104 262 6" "168 -5 -104 -15 6" "192 -14 -90 80 8" "204 -20 -86 60 8" "228 0 -78 90 14" "240 0 -84 90 10" "1270 -40 -84 50 6" "1300 40 -104 5 6" "2150 -60 -95 20 6" 2>&1 | grep solved -i
python3 tools/video_match.py rank $S/rank1 4 36 42 96 144 150 216 254 264 276 1360 1402
