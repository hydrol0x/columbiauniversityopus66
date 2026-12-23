import pycolmap,sys,os,shutil,math
d,ov=sys.argv[1],int(sys.argv[2]); lo,hi=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,10**9)
out=d+'_sfm'; shutil.rmtree(out,ignore_errors=True); os.makedirs(out); db=out+'/db.db'
names=[n for n in sorted(os.listdir(d)) if n.endswith('.png') and lo<=int(n[1:7])<=hi]
f=180/math.tan(math.radians(55.5/2)); ro=pycolmap.ImageReaderOptions(); ro.camera_model='RADIAL'; ro.camera_params=f'{f},320,180,-0.08,0.01'
eo=pycolmap.FeatureExtractionOptions(); eo.num_threads=2; eo.use_gpu=False; eo.sift.peak_threshold=.003; eo.sift.max_num_features=4000; eo.sift.first_octave=-1
pycolmap.extract_features(db,d,image_names=names,camera_mode=pycolmap.CameraMode.SINGLE,reader_options=ro,extraction_options=eo,device=pycolmap.Device.cpu)
mo=pycolmap.FeatureMatchingOptions(); mo.num_threads=2; mo.use_gpu=False
po=pycolmap.SequentialPairingOptions(); po.overlap=ov; po.quadratic_overlap=True; po.loop_detection=False
pycolmap.match_sequential(db,pairing_options=po,matching_options=mo,device=pycolmap.Device.cpu)
io=pycolmap.IncrementalPipelineOptions(); io.num_threads=2; io.ba_refine_focal_length=False; io.ba_refine_extra_params=False; io.ba_refine_principal_point=False; io.multiple_models=False
r=pycolmap.incremental_mapping(db,d,out,io)
for k,m in r.items(): print(k,m.summary())
