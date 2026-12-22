# video_match
cd /tmp/claude-0/s/948675706019/scratchpad/edging
D=drone1,drone2; T=tour,kid,oct23
( python3 ortho.py o_ue.jpg 12 -76 118 76 12 $D 8 &
python3 ortho.py o_un.jpg -100 60 60 198 11 $D 8 &
python3 ortho.py o_fu.jpg -120 -205 -44 -118 14 $D 8 &
python3 ortho.py o_he.jpg 44 -262 118 -118 14 $D 8 &
python3 ortho.py w_nw.jpg -56 -118 -38 -90 55 $T 40 &
python3 ortho.py w_ne.jpg 36 -118 54 -90 55 $T 40 &
wait )
