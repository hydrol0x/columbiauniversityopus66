from ac import *
c=(2700,1050,1000)
for n,x,y in [('door bottom L',500,940-511),('bar L',500,688-511),('frame left bottom',412,935-511),('frame right',626,800-511),('frame left',408,800-511),('fence post foot (x 76.6,z46.85)',255,945-511),('fence top (48.06)',255,818-511),('lantern apex 50.48 at wall?',215,585-511),('curb top',255,893-511)]:
    r=ray(844,c,x,y); print(n,'x72.6',onx(r,72.6),'x72.3',onx(r,72.3),'x76.6',onx(r,76.6))
print(ray(844,c,500,300)[0])
