// scratch: static triangles whose three corners lie inside the footprint of the two halls and their gardens
#include "world.h"
int main(){ World w; w.cityRadius=60; if(!loadWorld(w)) return 1; buildKit(w); loadModels(w); buildGround(w); footprints(w); size_t g=w.st.i.size(); buildCampus(w); size_t n[3]={0,0,0};
 for(size_t i=g;i+2<w.st.i.size();i+=3){ bool in=true; float y=0; for(int k=0;k<3;k++){ vec3 p=w.st.v[w.st.i[i+k]].p; y+=p.y/3; in&=p.x>95.5f&&p.x<122.5f&&p.y>-239.5f&&p.y<-142.5f; } if(in) n[y>-187.3f?0:y<-194.9f?2:1]++; }
 printf("campus static in halls: hartley %zu gateway %zu wallach %zu\n",n[0],n[1],n[2]); }
