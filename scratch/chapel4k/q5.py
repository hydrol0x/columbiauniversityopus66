from fit import *
Q='tour:900'; YS=-5.92
def P(cx,cy,s=1.3,ox=2900,oy=1180): return (ox+cx/s,oy+cy/s)
def W(cx,cy,p=0): q=on(Q,P(cx,cy),1,YS+p); return round(float(70.2-q[0]),3),round(float(q[2]),3)
def D(cx,cy,d): q=on(Q,P(cx,cy),0,70.2-d); return round(float(q[1]-YS),3),round(float(q[2]),3)
print('shelf back corner top',W(556,345),'bottom',W(556,412))
d=W(556,345)[0]
for n,(x,y) in dict(top_front=(470,340),bot_front=(470,412)).items(): print(n,D(x,y,d))
p=D(470,340,d)[0]
for n,(x,y,pp) in dict(shelf_l_top=(45,595,p),shelf_l_bot=(62,645,p),shelf_r_top=(470,340,p),shelf_r_b=(470,412,p),cav_r=(500,445,.12),fr_tl=(165,665,.06),fr_tr=(507,505,.06),pan_tl=(205,692,.06),pan_tr=(505,540,.06),pan_bl=(218,768,.06),pan_br=(525,630,.06),
  arc_ol=(192,820,.10),arc_or=(548,672,.10),arc_or2=(575,745,.10),op_l=(280,880,-.0),op_r=(530,783,0.0),op_lb=(385,1270,0),op_rb=(648,1270,0),foot_ol=(270,1270,.1),foot_or=(722,1270,.1),blk_l=(142,490,.12),blk_r=(462,290,.12),blk_rb=(470,335,.12),bl_step=(365,345,.12),
  win_tl=(152,155,0),win_tr=(285,45,0),win_br=(362,350,0),win_il=(188,160,-.2),winb=(255,420,-.2),box_l=(85,745,.1),box_r=(150,745,.1),box_b=(120,800,.1),pil=(575,500,0),pil2=(760,1200,0),bell=(735,790,.1)).items(): print(n,W(x,y,pp))
print('---corners'); 
for n,(x,y) in dict(c1=(60,650),c2=(150,1270),c3=(5,480),c4=(20,1250)).items(): print(n,W(x,y,0),'on back wall:',[round(float(k),3) for k in on(Q,P(x,y),0,70.2)])
