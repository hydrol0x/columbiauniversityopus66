// cover OUT: straight-down coverage of the building at 2 cm: prints openings (cells inside the outline that see the ground)
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>
#include <queue>
int main(int c,char**v){ const float C=.02f,X0=-41,Y0=-261.2f; const int W=4060,H=2560; std::vector<float> z(size_t(W)*H,-1e9f); FILE*f=fopen(v[1],"rb"); float d[10]; float tx=atof(v[2]),ty=atof(v[3]);
 while(fread(d,4,10,f)==10){ float x[3],y[3],q[3]; for(int i=0;i<3;i++){ x[i]=d[i*3]+tx*0; y[i]=d[i*3+1]; q[i]=d[i*3+2]; x[i]-=tx*(q[i]-40); y[i]-=ty*(q[i]-40);} float D=(x[1]-x[0])*(y[2]-y[0])-(y[1]-y[0])*(x[2]-x[0]); if(std::fabs(D)<1e-9f) continue;
  int x0=std::max(0,int(std::ceil((std::min({x[0],x[1],x[2]})-X0)/C-.5f))),x1=std::min(W-1,int(std::floor((std::max({x[0],x[1],x[2]})-X0)/C-.5f))),y0=std::max(0,int(std::ceil((std::min({y[0],y[1],y[2]})-Y0)/C-.5f))),y1=std::min(H-1,int(std::floor((std::max({y[0],y[1],y[2]})-Y0)/C-.5f)));
  for(int j=y0;j<=y1;j++) for(int i=x0;i<=x1;i++){ float px=X0+(i+.5f)*C,py=Y0+(j+.5f)*C,u=((px-x[0])*(y[2]-y[0])-(py-y[0])*(x[2]-x[0]))/D,w=((x[1]-x[0])*(py-y[0])-(y[1]-y[0])*(px-x[0]))/D; if(u<-1e-5f||w<-1e-5f||u+w>1.00001f) continue; float t=q[0]+u*(q[1]-q[0])+w*(q[2]-q[0]); float&g=z[size_t(j)*W+i]; if(t>g) g=t; } }
 std::vector<char> s(size_t(W)*H,0); for(int j=0;j<H;j++) for(int i=0;i<W;i++){ size_t k=size_t(j)*W+i; if(z[k]<44&&!s[k]){ std::vector<size_t> Q{k}; s[k]=1; int a=i,b=i,e=j,g=j; size_t n=0; while(!Q.empty()){ size_t q=Q.back(); Q.pop_back(); n++; int x=q%W,y=q/W; a=std::min(a,x); b=std::max(b,x); e=std::min(e,y); g=std::max(g,y); for(int m=0;m<4;m++){ int p=x+(m==0)-(m==1),r=y+(m==2)-(m==3); if(p<0||r<0||p>=W||r>=H) continue; size_t t=size_t(r)*W+p; if(!s[t]&&z[t]<44){ s[t]=1; Q.push_back(t);} } } if(n>=1&&!(a==0||b==W-1||e==0||g==H-1)) printf("%.4f m2  x %.2f..%.2f  y %.2f..%.2f\n",n*C*C,X0+a*C,X0+(b+1)*C,Y0+e*C,Y0+(g+1)*C); } } }
