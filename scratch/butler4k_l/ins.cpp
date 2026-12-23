#include <cstdio>
#include <vector>
#include <cmath>
#include <cstdlib>
struct V{float x,y,z;}; V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} V X(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} float D(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
struct T{V a,e,f;float id;}; std::vector<T> t; float hit(V o,V d,int&k){ float b=1e9; k=-1; for(size_t i=0;i<t.size();i++){ auto&q=t[i]; V p=X(d,q.f); float det=D(q.e,p); if(std::fabs(det)<1e-9f) continue; float v=1/det; V s=o-q.a; float u=D(s,p)*v; if(u<0||u>1) continue; V r=X(s,q.e); float w=D(d,r)*v; if(w<0||u+w>1) continue; float g=D(q.f,r)*v; if(g>1e-3f&&g<b){b=g;k=int(i);} } return b; }
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); float d[10]; float x0=atof(v[2]),x1=atof(v[3]),y0=atof(v[4]),y1=atof(v[5]),z=atof(v[6]); while(fread(d,4,10,f)==10){ V a{d[0],d[1],d[2]},b{d[3],d[4],d[5]},e{d[6],d[7],d[8]}; t.push_back({a,b-a,e-a,d[9]}); }
 for(float y=std::floor(y0*5)/5+.1f;y<y1;y+=.4f) for(float x=std::floor(x0*5)/5+.1f;x<x1;x+=.2f){ int k; V o{x,y,z}; int n=0; char s[400]; int m=0; float ce=hit({x,y,42},{0,0,1},k)+42; float cid=k<0?-1:t[k].id; for(int i=0;i<24;i++){ float a=(i+.37f)*6.2831853f/24; V r{std::cos(a),std::sin(a),.004f}; if(hit(o,r,k)<14) continue; V p{o.x+14*r.x,o.y+14*r.y,o.z+14*r.z}; if(hit(p,{.003f,.002f,1},k)<90) continue; n++; m+=snprintf(s+m,sizeof s-m," %.0f",a*57.3f); } if(n) printf("(%.1f %.1f) ceiling %.2f id %.0f open %d:%s\n",x,y,ce,cid,n,s); } }
