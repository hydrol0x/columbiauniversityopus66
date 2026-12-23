S=/tmp/claude-0/s/948675706019/scratchpad
while IFS='|' read d c n; do [ -f "$S/refs/$d/sheet.jpg" ] && continue; timeout 1500 python3 $S/fetch_refs.py "$S/refs/$d" "Category:$c" ${n:-14} 1280 >/dev/null 2>&1; done <<'L'
low|Low Memorial Library|18
butler|Butler Library|16
hamilton|Hamilton Hall (Columbia University)
johnjay|John Jay Hall (Columbia University)
hartley|Hartley Hall (Columbia University)
wallach|Wallach Hall (Columbia University)
furnald|Furnald Hall (Columbia University)
pulitzer|Pulitzer Hall (Columbia University)
dodge|Miller Theatre Dodge Hall (Columbia University)
lewisohn|Lewisohn Hall (Columbia University)
mathematics|Mathematics Hall (Columbia University)
southfield|South Field (Columbia University)
collegewalk|College Walk (Columbia University)
earl|Earl Hall (Columbia University)
kent|Kent Hall (Columbia University)
philosophy|Philosophy Hall (Columbia University)
avery|Avery Architectural and Fine Arts Library
stpauls|St. Paul's Chapel (Columbia University)
buell|Buell Hall (Columbia University)
uris|Uris Hall (Columbia University)
pupin|Pupin Hall
noco|Northwest Corner Building (Columbia University)
cepsr|Schapiro CEPSR
sundial|Sundials on the Morningside Heights Campus of Columbia University
vanamringe|Van Amringe Memorial
statues|Statues and sculptures on Columbia University's Morningside Heights campus|24
lerner|Lerner Hall (Columbia University)
sipa|International Affairs Building (Columbia University)
law|Jerome L. Greene Hall
casaitaliana|Casa Italiana (Columbia University)
barnard|Barnard College campus|24
teachers|Teachers College, Columbia University|20
riversidechurch|Riverside Church|20
grantstomb|Grant's Tomb|20
sakura|Sakura Park
interchurch|Interchurch Center
union|Union Theological Seminary (New York City)|18
msm|Manhattan School of Music
jts|Jewish Theological Seminary of America
stjohn|Cathedral of St. John the Divine|20
stlukes|St. Luke's Hospital (Manhattan, New York City)
morningsidepark|Morningside Park (Manhattan)|20
morningsidedrive|Morningside Drive (Manhattan)
notredame|Church of Notre Dame (New York City)
bway116|Broadway and 116th Street, Manhattan
bway115|Broadway and 115th Street, Manhattan
bway110|Broadway above 110th Street|18
claremont|Claremont Avenue (Manhattan)
subway116|116th Street – Columbia University (IRT Broadway – Seventh Avenue Line)
revsonviews|Views of Amsterdam Avenue from Revson Plaza
bwaypres|Broadway Presbyterian Church (Manhattan)
knox|Knox Hall (Columbia University)
inthouse|International House of New York
L
echo done
