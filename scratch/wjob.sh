. $S/env.sh; export POSES=$S/poses_pool.json; $S/slot python3 tools/video_match.py rank $S/gst/w 300 316 324 344 372 412 744 924 1336 1360 1444 1216 2>&1 | tail -13; python3 $S/sheet.py $S/gst/w 12
