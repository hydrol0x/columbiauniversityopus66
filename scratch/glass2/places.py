import re
p='src/bench.cpp'; s=open(p).read(); i=s.index('static const struct { const char *n, *light;'); j=s.index('static const int NP',i)
s=s[:i]+'''static const struct { const char *n, *light; float x, y, z, yaw, pitch, fov; } kPlaces[] = {
    {"NoCo plaza", "overcast", -37, 142.4f, 1.7f, 161, 20, 62}, {"Lerner", "overcast", -88, -193.9f, 1.7f, -24, 13, 62}, {"Law School", "overcast", 138.6f, -66.2f, 1.7f, 18, 6, 62}, {"Reading room", "overcast", -12.7f, 157, 1.7f, -8, 6, 62}, {"College Walk", "overcast", -116, -104.5f, 1.7f, -5, 6, 62}};
'''+s[j:]; open(p,'w').write(s)
