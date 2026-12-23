# morningside gaps with one column printed
GAPAT=$1 ./build/morningside --gaps 2>&1 | grep -E "^y |Lewis|Earl|Mathem|Philos"
awk "$2" assets/world/caps.txt
