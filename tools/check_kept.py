#!/usr/bin/env python3
"""Looks for variables the kept world (src/kept.h) would forget. Prints nothing when all is well; build first.

The building of the world leaves some of its results outside of struct World, in variables of single files. A start that
reads the kept world does not build, so every such variable that is read later has to be handed over (the functions
keeps...() that all() in src/kept.cpp calls). This runs the program once without a window (--statics), which lists the
variables that building changed, and follows the calls from main() through the program's own code, leaving out what only
builds or tests. A variable that is changed, can be reached and is not handed over is named here with the way that leads
to it. Linux only, needs objdump. It starts the program: here run it as  $SLOT python3 tools/check_kept.py ./build/morningside"""
import bisect, collections, re, subprocess, sys
EXE = sys.argv[1] if len(sys.argv) > 1 else './build/morningside'
# only build or test: the walk with a kept world never gets there
CUT = ('buildAll(', 'loadWorld(', 'walkTest(', 'bake(', 'robotTest(', 'truthInit(', 'navBake(', 'stage(', 'cameraTest(', 'moveTest(', 'soundListen(', 'personTest(', 'crowdTest(', 'peopleTest(', 'checkTreeBeds(', 'findGaps(', 'findHoles(', 'stoneTest(', 'staticsBefore(', 'staticsAfter(')
# read later, and right all the same: name in the program, and why
FINE = {
    'inside::(anonymous namespace)::gGlass': 'the interiors open their doors at every start, after the world stands (main.cpp)', 'inside::(anonymous namespace)::gSites': 'the same', 'inside::(anonymous namespace)::gPlans': 'the same', 'inside::(anonymous namespace)::gWin': 'the same (findPanes in open())', 'inside::(anonymous namespace)::gWinV': 'the same',
    'assignRooms(World&)::Q': 'a table that never changes',
    'gFrom': 'who made what, for --zfight, which never starts with a kept world',
    'main::app': 'the World itself is in it, and the kept world is read into it',
    'shopFloor(World&, ShopWall const&)::last': 'only read while building; it lies right behind the table kKinds, and the loop over that table in leafTable() ends at its address',
    'gRoot': 'where the assets lie, found anew', '__libc_single_threaded@GLIBC_2.32': 'of the system', 'Json::operator[](char const*) const::nul': 'always empty',
    '(anonymous namespace)::placeX': 'filled anew by places() at the head of every step of the traffic', '(anonymous namespace)::placeY': 'the same', '(anonymous namespace)::nearCars': 'the same: written by think() before it reads it',
    '(anonymous namespace)::onWay': 'made by places() in the first step, for its count (next line) begins at 0', '(anonymous namespace)::places()::of': 'the same',
    '(anonymous namespace)::think((anonymous namespace)::Car&, float, vec3 const*)::longest': 'a number out of a table that never changes',
    '(anonymous namespace)::road': 'only read by make() of area_markings.cpp, which does nothing once `made` is set', '(anonymous namespace)::sign': 'the same',
    '(anonymous namespace)::sheets()::done': 'read from its file at the first call', '(anonymous namespace)::sheets()::C': 'the same',
    'founts()::done': 'the same: the typefaces are read from their file at the first letter set, in every start', 'founts()::F': 'the same',
    '(anonymous namespace)::readPics()::done': 'the same', '(anonymous namespace)::gPic': 'the same', '(anonymous namespace)::state': 'the same (skyline.cpp)', '(anonymous namespace)::file': 'the same (skyline.cpp)', 'Skyline::tone(int, vec3&)::read': 'the same',
    '(anonymous namespace)::folded': 'the same (skyline.cpp): filled with `state`', 'Renderer::printLetters(bool)::px4': 'the picture of the letters, read from its file when drawing begins and given back row by row', 'Renderer::stepRooms(bool, float, float)::v': 'filled anew before every use',
}
def fine(n): return n in FINE or n.startswith(('guard variable', 'parallelFor(', 'load::', 'kept::', '(anonymous namespace)::sign('))
def out(*a): return subprocess.run(a, capture_output=True, text=True, errors='replace').stdout
changed = {}
r = subprocess.run([EXE, '--statics'], capture_output=True, text=True, errors='replace')
for l in r.stdout.splitlines():
    m = re.match(r'STATIC\t([0-9a-f]+)\t(.*?)\t(.*)$', l)
    if m: changed[int(m[1], 16)] = m[2]
if r.returncode or not changed: sys.exit('check_kept: ' + EXE + ' --statics gave no list')
syms = collections.defaultdict(list)
for l in out('objdump', '-t', EXE).splitlines():
    m = re.match(r'([0-9a-f]+) (.{7}) (\S+)\t([0-9a-f]+) (.*)', l)
    if m and (m[3].startswith(('.text', '.data', '.bss', '.rodata'))): syms[int(m[1], 16)].append((m[3], int(m[4], 16), m[5].replace('.hidden ', '').strip()))
at = sorted(syms); name = {a: min((n[2] for n in syms[a]), key=len) for a in at}
plain = subprocess.run(['c++filt'], input='\n'.join(name[a] for a in at), capture_output=True, text=True).stdout.split('\n'); D = dict(zip(at, plain))
def owner(a):
    i = bisect.bisect_right(at, a) - 1
    for k in range(i, max(-1, i - 6), -1):
        if any(at[k] + max(n[1], 1) > a for n in syms[at[k]]): return at[k]
refs = collections.defaultdict(set); cur = None
head = re.compile(r'^([0-9a-f]+) <.*>:$'); addr = re.compile(r'(?:#\s+|call\s+|j\w+\s+)([0-9a-f]+) <')
p = subprocess.Popen(['objdump', '-d', '--no-show-raw-insn', EXE], stdout=subprocess.PIPE, text=True, errors='replace')
for l in p.stdout:
    m = head.match(l)
    if m: cur = int(m[1], 16); continue
    m = addr.search(l)
    if m and cur is not None: refs[cur].add(int(m[1], 16))
to = {f: {o for o in map(owner, t) if o is not None and o != f} for f, t in refs.items()}
handed = {t for f, s in to.items() if re.match(r'(void )?(\w+::)*keeps\w*\(kept::File&\)', D.get(f, '')) for t in s}
# what is one call further (templates of kept.h take the variable's address from the function itself, so this is enough)
cut = {a for a in at if D[a].startswith(CUT)}; seen = {}; todo = [(a, None) for a in at if name[a] == 'main']
while todo:
    a, b = todo.pop()
    if a in seen or a in cut or re.match(r'(void )?(\w+::)*keeps\w*\(', D[a]): continue
    seen[a] = b; todo += [(t, a) for t in to.get(a, ())]
if len(seen) < 500 or not handed: sys.exit('check_kept: could not follow the program (%d functions, %d variables handed over)' % (len(seen), len(handed)))
bad = 0
for a in at:
    if a not in seen or a in handed or a not in changed or fine(D[a]) or not any(n[0].startswith(('.data', '.bss')) for n in syms[a]): continue
    way = []; k = a
    while k is not None and len(way) < 7: way.append(D[k][:60]); k = seen[k]
    print('%s (%s): set while the world is built and read later, but not kept. Hand it over like keepsTraffic, see src/kept.h\n    %s' % (D[a], changed[a], '  <-  '.join(way))); bad = 1
# Renderer::stuffs() runs while the world is still being read: it may only use what kept::early() has brought
early = {t for f, s in to.items() if D.get(f, '').startswith('keepsRooms(') for t in s}; been = set(); todo = [a for a in at if D[a].startswith('Renderer::stuffs(')]
if not todo: sys.exit('check_kept: no Renderer::stuffs()')
while todo:
    a = todo.pop()
    if a in been: continue
    been.add(a); todo += to.get(a, ())
for a in sorted(been & handed & set(changed) - early): print(D[a] + ': used by Renderer::stuffs(), which runs while the world is still being read. Load it later, or hand it over in kept::early()'); bad = 1
sys.exit(bad)
