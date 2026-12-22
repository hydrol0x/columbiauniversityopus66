# film.py with my own cameras for the porch frames (runs video_match on the rented machine)
import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv[0]=S+'film.py'
src=open(S+'film.py').read(); mine=json.load(open(S+'chapel4k/poses.json'))
src=src.replace("def poses(f): p=REF+f+'.poses.json'; return json.load(open(p)) if os.path.exists(p) else {}","def poses(f):\n    p=REF+f+'.poses.json'; q=json.load(open(p)) if os.path.exists(p) else {}\n    for k,c in MINE.items():\n        a,s=k.split(':')\n        if a==f: q[s]=c\n    return q")
exec(compile(src,'film.py','exec'),{'__name__':'__main__','MINE':mine,'__file__':S+'film.py'})
