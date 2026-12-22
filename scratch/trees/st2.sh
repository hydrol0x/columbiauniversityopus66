T=$1; for d in $T/main2 $2; do cd $d; ninja -C build 2>&1 | grep -E "error"; TREESTATS=1 ./build/morningside --walk /dev/null 2>&1 | grep -E "segs|wires"; echo ====; done
