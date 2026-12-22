import json,sys,urllib.request
def gql(q,v=None):
    r=urllib.request.Request('https://api.runpod.io/graphql',json.dumps({'query':q,'variables':v or {}}).encode(),{'content-type':'application/json','Authorization':'Bearer dummy','User-Agent':'curl/8'})
    try: return json.load(urllib.request.urlopen(r,timeout=60))
    except urllib.error.HTTPError as e: return {'http':e.code,'body':e.read()[:800].decode(errors='replace')}
if __name__=='__main__':
    d=gql('query { gpuTypes { id displayName memoryInGb lowestPrice(input:{gpuCount:1, secureCloud:true}) { uninterruptablePrice minVcpu minMemory stockStatus maxUnreservedGpuCount } } myself { pods { id name desiredStatus costPerHr } } }')
    print(d.get('errors'),d.get('http'),d.get('body')); D=d.get('data') or {}
    g=[(x['lowestPrice']['uninterruptablePrice'],x) for x in D.get('gpuTypes',[]) if x['lowestPrice'] and x['lowestPrice']['uninterruptablePrice']]
    for p,x in sorted(g,key=lambda t:t[0])[:22]: print(p,x['id'],x['memoryInGb'],x['lowestPrice'])
    print('pods already in the account:',len((D.get('myself') or {}).get('pods') or []))
    d=gql('query { __type(name:"PodFindAndDeployOnDemandInput") { inputFields { name type { name kind ofType { name } } } } }'); print([ (f['name'],f['type']['name'] or (f['type']['ofType'] or {}).get('name')) for f in ((d.get('data') or {}).get('__type') or {}).get('inputFields',[])] or d)
