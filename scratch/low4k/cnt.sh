ninja -C build | tail -1; ./build/morningside --walk tests/walks.txt 2>&1 | grep -E "LOWTRIS|TT |walk test|error"
