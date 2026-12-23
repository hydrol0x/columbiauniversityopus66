R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('src/world.cpp',[('.511f, 1.273f, 2.42f, 40}','.518f, 1.270f, 2.26f, 40}')])
sub('src/area_northplaza.cpp',[
 ('KTOP{140, 120, 116}, DARKB{186, 180, 200}','KTOP{162, 143, 137}, DARKB{146, 136, 154}'),
 ('mul(Tint{166, 180, 196}, c)','mul(Tint{152, 165, 181}, c)'),
 ('M_PAINT, {128, 128, 122}, 16); } }','M_PAINT, {146, 146, 141}, 16); } }')])
sub('shaders/gbuffer.frag',[('mix(1., .925 + .15 * h1, seen) * mix(vec3(1.), mix(vec3(.975, 1., 1.03), vec3(1.035, 1., .96), h2), seen)','mix(1., .955 + .09 * h1, seen) * mix(vec3(1.), mix(vec3(.99, 1., 1.012), vec3(1.012, 1., .985), h2), seen)')])
