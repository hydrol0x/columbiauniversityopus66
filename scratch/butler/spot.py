import json,re,sys
src=open('/home/user/columbiauniversityopus66/tools/cook_world.py').read()
import math
i=src.index('def ll2loc'); 
# collect constants above
pre='\n'.join(l for l in src[:i].splitlines() if re.match(r'^(LAT|LON|K|ORG|ROT|THETA|FT|[A-Z0-9_, ]+=|import math|from pyproj)',l))
fn=src[i:].split('\ndef ')[0].split('\n\n')[0]
