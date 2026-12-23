MASONRY_STATS=1 ./build/morningside --walk tests/walks.txt 2>&1 | grep -E "^law:|walk test"
./build/morningside --where law_ 2>&1 | awk '{print $1}' | sort | uniq -c | sort -rn | head -20
