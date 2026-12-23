import sys,os; sys.path.insert(0,"/tmp/claude-0/s/948675706019/scratchpad/agentB"); from rd import *
want="campus_lamp campus_bench stone_bench exedra_bench cafe_set trash_campus chain_post bike_rack flagpole iron_gate_leaf fence_panel bollard blue_light_phone notice_board nyc_lamp nyc_signal street_sign parking_sign hydrant mailbox trash_nyc bus_shelter subway_entrance newsbox planter_tree_pit muni_meter scaffold_bay halal_cart car_sedan car_suv car_taxi car_hatch van_delivery bus_mta water_tower ac_unit_roof chimney_pots roof_vent ac_window fire_escape".split()
idx=open(R+"assets/models/street_index.txt").read().split(); print("missing idx",set(want)-set(idx),"extra",set(idx)-set(want),"dupes",len(idx)-len(set(idx)))
for n in want:
    q=load(R+"assets/models/"+n+".mdl"); out=[]
    for l,(v,i) in enumerate(q["lods"]):
        P=v[:,:12].copy().view(np.float32).astype(float); N=v[:,12:16].copy().view(np.uint32)[:,0]; d=lambda s:(((N>>s)&1023).astype(int)+512)%1024-512; N=np.stack([d(0),d(10),d(20)],1)/511.; t=i.reshape(-1,3); g=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); a=np.linalg.norm(g,axis=1); bad=(g*(N[t].sum(1))).sum(1)<-.1*a; out.append((len(t),int(bad.sum()),round(float(a[bad].sum()/2),4),int((a<1e-9).sum())))
        if l==0: P0=P; v0=v
    cp=v0[v0[:,27]==val["M_CARPAINT"]][:,24:27]; m=sorted({nm[x] for x in np.unique(v0[:,27])})
    print(n,[o[0] for o in out],"flipped",[o[1] for o in out],"area",[o[2] for o in out],"degen",[o[3] for o in out],"|",*P0.min(0).round(2),"..",*P0.max(0).round(2),"|","paint "+str(np.unique(cp,axis=0).tolist()) if len(cp) else "", ",".join(x for x in m if x in("GLOBE","LAMPGLOW","HEAD","TAIL","SIGN","GLASS","CARGLASS")))
