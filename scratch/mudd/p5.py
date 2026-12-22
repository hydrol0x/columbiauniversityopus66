import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=None):
    global s
    c=s.count(a); assert c and (n is None or c==n),(c,a[:90]); s=s.replace(a,b)
rep('z = 48.95f; z < 53.6f; z += .83f','z = 48.12f; z < 53.6f; z += .61f'); rep('z = 48.95f; z < 53.2f; z += .83f','z = 48.12f; z < 53.2f; z += .61f')
rep('z = 47.29f; z < 53.2f; z += .83f','z = 47.51f; z < 53.2f; z += .61f'); rep('j < 7; j++) { const float u = A + 1.2f','j < 9; j++) { const float u = A + 1.2f'); rep('z = 47.29f + .83f * j;','z = 47.51f + .61f * j;'); rep('r.vline(u, z, z + .83f, .02f, JOINT, P)','r.vline(u, z, z + .61f, .02f, JOINT, P)')
rep('int j = 0; j < 5; j++) { const float h = z - .17f + FL / 5 * j;','int j = 0; j < 8; j++) { const float h = z + FL / 8 * j;',2)
rep('int j = 0; j < 5; j++) { const float h = z - .12f + FL / 5 * j;','int j = 0; j < 8; j++) { const float h = z - .12f + FL / 8 * j;',2)
rep('z = 54.3f; z < 79; z += .934f * 2','z = 54.21f; z < 79; z += FL / 4'); rep('z = 54.3f; z < 79; z += .934f','z = 54.21f; z < 79; z += FL / 8')
rep('51.3f','51.17f')
open(p,'w').write(s)
