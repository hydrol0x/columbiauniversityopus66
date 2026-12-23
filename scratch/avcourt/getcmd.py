import json,sys
key=sys.argv[1]
for l in open('/root/.claude/projects/-home-user-columbiauniversityopus66/dab9f69e-3205-537a-a294-760f546510f1/subagents/agent-a0bfdba890d5ebb32.jsonl'):
    if key not in l or '"tool_use"' not in l: continue
    d=json.loads(l)
    for x in (d.get('message') or {}).get('content',[]):
        if isinstance(x,dict) and x.get('type')=='tool_use' and key in x['input'].get('command',''): c=x['input']['command']; i=c.index("<<'E'\n")+6; print(c[i:c.index('\nE\n',i)]); sys.exit()
