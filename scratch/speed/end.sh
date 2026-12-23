S=/tmp/claude-0/s/948675706019/scratchpad
$S/speed/binshots.sh mn mn; python3 $S/speed/pcmp.py mn q | cut -c1-118 | awk '/average/ || / mean 0\.(0[5-9]|[1-9])/ || / mean [1-9]/'
ls -d /dev/shm/bin_* /dev/shm/sp_*; du -sh /dev/shm/glcache
