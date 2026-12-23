set -e
for k in gi open basis; do t=$(date +%s); ./build/morningside --bake $k 2>&1 | tail -2; echo "bake $k $(( $(date +%s)-t )) s"; done; ls -la assets/light
