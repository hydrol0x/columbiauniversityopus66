# counts.sh OUT [env]: triangles, vertex runs, clipped triangles, fragments per place
O=$1; shift
for c in 0x82EF 0x82F0 0x82F7 0x82F4; do echo "== $c"; env "$@" NOPICS=1 COUNT=$c QUICK=6 xvfb-run -a -s "-screen 0 3200x2000x24" ./build/morningside --bench --size 3024 1800 2>/dev/null | tee $O.$c.txt; done
