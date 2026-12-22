import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from res import res
def lay(n,a,b):
    if n==1: return a.replace(".difference(R(-22.05, -50, 21.05, -48.5))",".difference(R(-22.05, -50, 21.05, -48.5)).difference(R(-119.5, -71.4, -116.6, -61.35))      # less the screen wall between Dodge and Lewisohn (b_dodge.cpp)")+[l for l in b.splitlines(1) if l.startswith('BRICKWALK')][0]
    if n==2: return "stair((50.2, -88.6, 53.4, -75.6), \"N\", \"walk\", 46.3)          # by Kent; Dodge's side has a door and sunken yards there\n"+a.splitlines(1)[1]
    if n==3: return a
res('tools/campus_layout.py',lay); res('tests/walks.txt',lambda n,a,b:a+b)
p='src/b_dodge.cpp'; s=open(p).read()
def rep(a,b,c=1):
    global s; assert s.count(a)==c,(s.count(a),a[:70]); s=s.replace(a,b)
rep('const float xe = -50.72f, ys = -88.35f, yn = -73.0f;','const float xe = -50.0f, ys = -88.35f, yn = -73.2f;')
rep('{{-51.2f, y - t, 42.8f}, {-40.8f, y - t, 42.8f}, {-40.8f, y - t, 43.42f}, {-51.2f, y - t, 46.48f}}','{{-50.4f, y - t, 42.8f}, {-41.3f, y - t, 42.8f}, {-41.3f, y - t, 43.62f}, {-50.4f, y - t, 46.86f}}')
rep('{-40.8f, y + t, 42.8f}, {-40.8f, y + t, 43.42f}, f[2]','{-41.3f, y + t, 42.8f}, {-41.3f, y + t, 43.62f}, f[2]')
rep('{-40.8f, y + t, 43.42f}, {-51.2f, y + t, 46.48f}','{-41.3f, y + t, 43.62f}, {-50.4f, y + t, 46.86f}')
rep('{{-51.6f, y, 46.15f}, {-51.0f, y, 46.15f}, {-41.0f, y, 43.17f}, {-40.5f, y, 43.15f}}','{{-50.9f, y, 46.6f}, {-50.1f, y, 46.6f}, {-41.6f, y, 43.42f}, {-41.2f, y, 43.42f}}')
open(p,'w').write(s)
