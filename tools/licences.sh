#!/bin/sh
# web/licences.txt: what the page says under "Licences", made from docs/licences. Every file there but the bare text of the Apache licence, which stands in full at the end of those that need it. Run it after a change there (tools/web_build.sh does)
cd "$(dirname "$0")/.."; { echo "Columbia University: the works of others in this page, and their licences"; echo; for f in docs/licences/*.txt; do [ "$(basename "$f")" = Apache-2.0.txt ] || { cat "$f"; echo; }; done; } > web/licences.txt
