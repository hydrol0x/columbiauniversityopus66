#!/bin/bash
# mshow.sh BRANCH: merge into the current tree and print what conflicts outside assets/world
b=$1; echo "== $b $(git log -1 --format=%h $b)"; git merge --no-edit ${H:-$b} 2>&1 | grep -E "CONFLICT|Merge made|rror|up to date"
for f in $(git diff --name-only --diff-filter=U | grep -v "^assets/"); do echo "#### $f"; awk '/^<<<<<<</{p=1} p{print FNR": "$0} />>>>>>>/{p=0}' $f | cut -c1-${2:-900}; done
