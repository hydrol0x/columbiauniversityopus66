T=$1; cd $2; ninja -C build 2>&1 | grep -E "error"; TREESTATS=1 ./build/morningside --walk /dev/null 2>&1 | grep DUMP
