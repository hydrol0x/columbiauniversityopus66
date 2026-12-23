import re
p='src/bench.cpp'; s=open(p).read(); i=s.index('static const struct { const char *n, *light;'); j=s.index('static const int NP',i)
s=s[:i]+'''static const struct { const char *n, *light; float x, y, z, yaw, pitch, fov; } kPlaces[] = {
    {"NoCo plaza", "overcast", -37, 142.4f, 1.7f, 161, 20, 62}, {"NoCo clear", "clear", -60, 150, 1.7f, 172, 22, 70}, {"NoCo close", "overcast", -84, 160, 1.7f, 178, 25, 75}, {"Low Plaza", "overcast", -.5f, -98, 1.7f, 90, 0, 62}, {"Broadway", "golden", -158, -140, 1.7f, 82, 5, 62}};
'''+s[j:]; open(p,'w').write(s)
