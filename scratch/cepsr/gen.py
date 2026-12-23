# put the new file together: old parts kept by line, new parts from the text files beside this script
import re
S='/tmp/claude-0/s/948675706019/scratchpad/cepsr/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4fee554b9c4a0d1a/'
import subprocess
old=subprocess.run(['git','show','5371d1c:src/b_cepsr.cpp'],cwd=W,capture_output=True,text=True).stdout.split('\n')
def upto(a,b): 
    i=next(k for k,l in enumerate(old) if a in l); j=next(k for k in range(i+1,len(old)) if b in old[k]); return old[i:j]
R=lambda n: open(S+n).read().rstrip('\n').split('\n')
out=R('head.txt')
def tall(l):
    return l.replace('const float s = .19f;','const float s = .235f;').replace('-s - .045f','-s - .085f').replace('s + .045f}','s + .085f}').replace('bar(m, {0, -.028f}, {0, .028f}','bar(m, {0, -.045f}, {0, .045f}').replace('{-1, 2.83f}, U, .00f','{-1, 2.78f}, U, .00f').replace('{-1, .05f}, {-1, 2.83f}, .05f, .16f','{-1, .05f}, {-1, 1.90f}, .05f, .16f').replace('{-1, 1.92f}, {-1, 2.01f}, .02f, .16f','{-1, 1.88f}, {-1, 1.98f}, -.03f, .16f').replace('{-1, 2.0f}, {-1, 2.84f}, .11f, SHADED','{-1, 1.97f}, {-1, 2.79f}, .06f, SHADED').replace('{-1, 2.0f}, {-1, 2.84f}, .106f, .106f','{-1, 1.97f}, {-1, 2.79f}, .056f, .056f').replace('{-1, 2.40f}, {-1, 2.436f}, .106f, .106f','{-1, 2.38f}, {-1, 2.41f}, .056f, .056f')
w=upto('struct HJ','// Stone laid block by block'); out+=w; out+=R('blocks_new.txt'); out+=['};']
out+=upto('// a furnished interior behind clear glass','// carved strip on the piers')
out+=R('orn.txt')
out+=upto('// white rail of the loggia','// a storey')
out+=R('front.txt'); out+=R('wing.txt')
out+=upto('// ==== the glass bridge','void cepsr(World& w)'); out+=R('main.txt')
out=[tall(l) if 'cp_tall' in l or l.startswith('        bar(m, {-1, s}') or l.startswith('        m.tint = {168, 196, 192}') else l for l in out]
open(W+'src/b_cepsr.cpp','w').write('\n'.join(out)+'\n'); print(len(out))
