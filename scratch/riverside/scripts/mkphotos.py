import json,os,sys,cv2,glob
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
M=json.load(open('raw/pick.json'));SELF={f['id']:next(l['href'] for l in f['links'] if l['rel']=='self') for f in json.load(open('raw/panoramax.json'))}
# file: (heading deg CCW from +X, or None = travel direction; what it shows)
D={
'3f4a620d_000':(254,"W 113th, southbound drive: very large elm at the park kerb, parked cars, double row of trees, dappled light (leaf-on)"),
'a727316e_056':(262,"West branch north of 124th: cracked asphalt park walk, wooded slope behind, parked cars both sides"),
'a727316e_092':(261,"West branch at 124th: 123rd St shelter ahead, concrete/hex walk about 5 m wide, black picket fence along the slope edge, granite kerb"),
'a727316e_096':(260,"123rd St shelter colonnade from the roadway: fluted columns, dark bracketed roof; walk flush with its floor"),
'a727316e_100':(258,"South end of the shelter, park walk and kerb, 25 mph sign, dense canopy beyond"),
'a727316e_116':(260,"West branch by the tomb mall: park walk under limbs, picket fence, tree trunks tight behind it; Riverside Church offices ahead"),
'a727316e_140':(281,"West branch at 121st: rough-faced stone pier/wall end on the park side, broken kerb, bare earth verge"),
'a727316e_152':(284,"Curve to 120th: spreading old tree over the walk, hatched buffer paint, Interchurch Center left"),
'a727316e_160':(270,"120th St corner: grass triangle, two-rail low iron fence, row of slatted benches and parapet behind, davit street light"),
'a727316e_172':(253,"119th St bus stop: planted median, hex/concrete walk, low stone parapet at the promenade edge"),
'a727316e_176':(253,"119th: big trunks in the kerb strip, low iron fence, lawn strip between kerb and promenade"),
'a727316e_184':(259,"117th-118th: grass strip with elms between the kerb and the promenade, no kerbside walk"),
'a727316e_220':(243,"South of 116th: planted median tree, service-road split, wall of park trees at right"),
'a727316e_248':(250,"114th crossing: davit signal pole, park walk, dark tree mass behind the promenade"),
'a727316e_260':(258,"113th crossing: paved park-side corner, parapet and benches in shade behind"),
'd97941d4_120':(None,"West branch near 125th, leaf-off: broken asphalt walk, leaf litter, slope of thin straight trunks"),
'd97941d4_130':(None,"West branch near the Amiable Child: patched asphalt walk 4-5 m wide, bare trunks and brown slope behind"),
'd97941d4_136':(None,"West branch at 121st, leaf-off: sycamore, cracked concrete walk, thin grass verge"),
'd97941d4_144':(None,"120th St corner, leaf-off: worn grass triangle with mud edge, low iron fence, benches, thicket behind the parapet"),
'd97941d4_148':(None,"119th bus stop, leaf-off: hex-paved walk, stone parapet, park map board; silhouettes of the lower trees"),
'd97941d4_170':(None,"113th, leaf-off: grey hex walk opening off the kerb, daffodil bed, parapet with benches"),
'd97941d4_174':(None,"112th tot lot: green play structure behind black iron fence right at the kerb"),
'd97941d4_190':(None,"South of 108th: iron picket fence behind the park walk, brown planted strip"),
'd7188684_000':(81,"W 107th-108th northbound, leaf-off: open two-lane roadway, walk and planted bank on the building side"),
'd7188684_003':(78,"W 108th-109th northbound, leaf-off: parked cars against a leaf-littered planted bank, long tree shadows on the asphalt"),
'd7188684_008':(79,"W 110th northbound: steep brown bank up to the service road, elms leaning over the drive"),
'd7188684_011':(80,"Cathedral Parkway junction: forsythia on the island bank, bare elms, signals"),
'd7188684_013':(73,"111th: island tip with ivy bank and trees, flexible posts"),
'd7188684_036':(80,"119th-120th northbound: planted median, Riverside Church side"),
'd7188684_052':(82,"122nd: Sakura Park corner, retaining wall, tomb lawns at left"),
'd7188684_057':(86,"124th: planted triangle, International House, forsythia"),
'd7188684_058':(84,"Claremont: knoll at left with bare trees, concrete walk and iron fence at right"),
'd7188684_061':(64,"East branch at 125th approach: Claremont slope, parked cars"),
'd7188684_072':(None,"Cherry Walk y 710: black pipe railing on a kerb, big riverside trunk, walkers for scale"),
'd7188684_078':(254,"Cherry Walk y 600: asphalt with cracks, continuous black pipe railing river side, B-pole lantern, grass verge"),
'd7188684_084':(263,"Cherry Walk y 474: south end of the pipe railing, leaning cherry over the water"),
'd7188684_085':(None,"Cherry Walk y 450: railing gone, open grass to the rip-rap, twin-arm parkway light"),
'd7188684_094':(268,"Cherry Walk y 276: path fork round an old cherry, W-beam guard rail, B-pole lantern on the parkway side"),
'd7188684_107':(298,"Looking across the parkway y 160: W-beam rail with block-out posts, cars, grassy median, sycamores and bare slope behind"),
'd7188684_109':(245,"Rip-rap y 132: tumbled grey quarry blocks 0.5-1.5 m, scrub in the joints, dirt desire line beside the asphalt, Hudson and Palisades"),
'd7188684_123':(259,"Rip-rap bay y -172: blocks spilling into the river, trunks on the verge"),
'd7188684_129':(249,"Cherry Walk y -302: Kwanzan cherry in bloom, asphalt with pale concrete slab bands, worn dirt track"),
'd7188684_134':(None,"Cherry Walk y -416: path fork round a leaf-strewn grass island"),
'd7188684_146':(263,"Cherry Walk y -658: guard rail, lanterns, row of bare trunks, seated person; lower Manhattan ahead"),
'3c60efa0_027':(None,"Leaf-on Cherry Walk y 261: cherry canopy to the ground, lush grass"),
'3c60efa0_057':(260,"Leaf-on Cherry Walk y 103: lantern, single tree, scrubby bank to the water"),
'3c60efa0_087':(260,"Leaf-on Cherry Walk y -62: closed green wall of the park slope left of the parkway"),
'3c60efa0_111':(270,"Leaf-on Cherry Walk y -190: concrete slab band, guard rail close to the path, rip-rap"),
'3c60efa0_147':(255,"Leaf-on Cherry Walk y -386: multi-stem riverside trees, dirt edge, faded centre line"),
'3c60efa0_165':(251,"Leaf-on Cherry Walk y -479: broad pale concrete slab across the path, tree tunnel"),
'3c60efa0_207':(256,"Leaf-on Cherry Walk y -701: wet asphalt, lantern row on the parkway side"),
'367c3de7_033':(279,"North end y 705: tan cast wall with wave/fish reliefs and black rail on top between path and parkway"),
'367c3de7_063':(260,"Leaf-on Cherry Walk y 553: pipe railing on its crumbling concrete kerb"),
'd883c594_001':(226,"West branch by the Amiable Child: parked cars, continuous canopy both sides"),
'd883c594_002':(114,"West branch looking north: walk widening, litter basket, weeds along the kerb"),
'd883c594_003':(101,"West branch looking north, roadway and Claremont side trees"),
'd883c594_004':(145,"Entrance to the Amiable Child path: patched asphalt, two boulders, B-pole post, grass and woods")}
H={'haer_134_cherry_walk_parkway_s.jpg':('NY-334-25','385134',None,None,268,60,'Cherry Walk and parkway looking south, exact spot not established: guard rail with block-outs, grass verge, open river edge'),
'haer_135_116_overlook_arcade.jpg':('NY-334-26','385135',-540,-120,20,49,"116th St overlook from the greenway: arcade of barred stone arches below the terrace, crook-neck lamps, W-beam rail, parkway light on concrete footing. Camera solved from the arch spacing and a lidar-located pole"),
'haer_136_123_shelter_front.jpg':('NY-334-27','385136',-417,434,143,80,'123rd St shelter from the hex-paved walk. Camera solved from the three visible piers'),
'haer_137_123_shelter_stairs.jpg':('NY-334-28','385137',-441,429,62,70,'Below the shelter: granite stair with cheek walls and a landing, asphalt lower walk, picket fence, B-pole lanterns (camera estimated)'),
'haer_130_101_lower_promenade.jpg':('NY-334-21','385130',None,None,None,60,'The same lower promenade at 101st St, outside the area: twin paths, central lawn over the tunnel with vent gratings, elm rows, benches and picket fence. Best analogue for y -450..100'),
'haer_133_stair_arch_detail.jpg':('NY-334-24','385133',None,None,None,60,'Stair and arch of the tunnel wall at 102nd St, outside the area: ashlar pattern, voussoirs, rounded piers, coping')}
O=[]
for k,(h,t) in D.items():
    f=f'photos/pano_{k}.jpg';m=M[k]
    if not os.path.exists(f): print('no file',k);continue
    O.append(dict(file=f.split('/')[-1],title=f"Panoramax {k.split('_')[0]} #{int(k.split('_')[1])}, {m['dt'][:10]}",page=SELF[m['id']],id=m['id'],licence=f"CC-BY-SA-4.0, {m['who'][0] if m['who'] else 'IraGersh'} via Panoramax",date=m['dt'],lat=m['lat'],lon=m['lon'],x=m['x'],y=m['y'],eye=1.4,heading=h if h is not None else (m['travel']-14)%360,heading_src='vanishing point against direction of travel, +-5 deg' if h is not None else 'direction of travel less the usual 14 deg camera offset, +-10 deg',hfov=67,shows=t))
for f,(c,n,x,y,h,v,t) in H.items():
    d=dict(file=f,title=f'HAER {c}',page=f'https://www.loc.gov/pictures/item/ny2021.photos.{n}p/',licence='public domain (US federal work, HAER)',date='2012 (Renee Bieretz, HAER)',x=x,y=y,eye=1.6,heading=h,hfov=v,shows=t);
    if x is not None: import math;d['lat'],d['lon']=None,None
    O.append(d)
E_=json.load(open('raw/extra.json')) if os.path.exists('raw/extra.json') else []
O+=E_
import shapely
R=json.load(open('/home/user/columbiauniversityopus66/assets/world/riverside.json'));CW=[shapely.Polygon(q['rings'][0],q['rings'][1:]) for q in R['paths'] if q['mat'] in('asphalt','concrete')];CW=shapely.union_all([g.buffer(0) for g in CW]).intersection(shapely.box(-600,-700,-528,700))
Z=__import__('numpy').frombuffer(open('/home/user/columbiauniversityopus66/assets/world/riverside_z.bin','rb').read(),'<f4',offset=20).reshape(701,171)
for o in O:
    x,y=o.get('x'),o.get('y')
    if x is None: continue
    if x<-530 and 'pano' in o['file'] and abs(y)<700:
        c=CW.intersection(shapely.LineString([(-600,y),(-528,y)]));L=[g for g in getattr(c,'geoms',[c]) if g.length>1]
        if L:
            g=min(L,key=lambda g:g.distance(shapely.Point(x,y)));o['x_gps']=x;o['x']=round(g.centroid.x,1);o['pos_src']='y from GPS (+-4 m), x moved to the centre of the path'
    elif o['file']=='pano_a727316e_096.jpg': o.update(x_gps=x,x=-418.0,y=476.3,pos_src='solved from the eight shelter piers and columns (+-2 m)')
    elif 'pano' in o['file']: o['pos_src']='GPS, +-5 m; the one frame solved against known geometry sat 3-6 m nearer the middle of the road than its fix'
    if -640<=o['x']<=-300 and abs(o['y'])<=700: o['ground']=round(float(Z[int((o['y']+700)/2),int((o['x']+640)/2)]),1)
have={o['file'] for o in O}
for f in sorted(os.listdir('photos')):
    if f.endswith('.jpg') and not f.startswith('sheet') and f not in have: print('undescribed',f)
json.dump(dict(_doc="Reference only, never to be copied into assets. x,y local metres; heading degrees CCW from +X (90 = uptown, 180 = river, 270 = downtown); hfov horizontal degrees (Pixel 3a XL, 26 mm equivalent). ground = NAVD88 height under the camera, add eye. pos_src and heading_src say how good each value is",photos=O),open('photos/photos.json','w'),indent=1,ensure_ascii=False);print(len(O))
