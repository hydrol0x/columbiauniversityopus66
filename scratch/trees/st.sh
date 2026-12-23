T=$1; cd $2; TREESTATS=1 ./build/morningside --walk /dev/null 2>&1 | grep segs
