#!/bin/sh
# Server, big files and page at one address, in a Cloudflare account that has nothing yet: everything lies beside the server, and no website is needed.
#   tools/one_place.sh https://campus.ACCOUNT.workers.dev/ [further words for tools/publish.sh, as --no-photos]
# Makes build-web/publish/data; the page is then https://campus.ACCOUNT.workers.dev/walk/index.html, and the bare address leads there (PAGE).
# Online: .github/workflows/deploy-web.yml with that address as "own", or by hand
#   cd server && npx wrangler deploy --var PAGE:ADDRESSwalk/index.html --var ORIGINS:ADDRESS-without-the-last-slash
set -e
cd "$(dirname "$0")/.."; A=${1%/}/; case "$A" in https://*.*/) ;; *) echo "the address of the server, please: https://campus.ACCOUNT.workers.dev/" >&2; exit 2;; esac; shift; O=build-web/publish
tools/publish.sh --server "$A" --data "$A" --page "${A}walk/" --out $O "$@"
rm -rf $O/data/walk; cp -al $O/site $O/data/walk
# every name but the page's own says what is in the file; the page is asked for anew each time, and may be found by search engines
cat >> $O/data/_headers <<'H'
/walk/index.html
  ! Cache-Control
  ! X-Robots-Tag
  Cache-Control: no-cache
H
n=$(find $O/data -type f | wc -l); big=$(find $O/data -type f -size +25600k | head -1); [ -z "$big" ] || { echo "$big is larger than Cloudflare takes" >&2; exit 1; }
echo "together $n files, $(du -sm $O/data | cut -f1) MB; the page: ${A}walk/index.html"
