// holes DUMP OUTDIR : orthographic z-buffer without culling; marks pixels whose nearest surface faces away, and roof pixels that fall to the ground
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>
#include <map>
#include <string>
#include <cstdlib>
struct T{float p[9];float id;}; typedef float F;
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); std::vector<T> t; T q; while(fread(&q,40,1,f)==1) t.push_back(q); fclose(f); fprintf(stderr,"%zu tris\n",t.size());
 float R=c>3?atof(v[3]):.06f; int n=0; struct D{float az,el;}; std::vector<D> ds{{0,89.9f}}; for(float el:{62.f,35.f,12.f}) for(int k=0;k<8;k++) ds.push_back({k*45.f+7,el}); ds.push_back({270,-25});
 for(auto d:ds){ float a=d.az*M_PI/180,e=d.el*M_PI/180; float w[3]={-cosf(e)*cosf(a),-cosf(e)*sinf(a),-sinf(e)}; // view direction into the scene
  float r[3]={-sinf(a),cosf(a),0}; float u[3]={r[1]*-w[2]-r[2]*-w[1], r[2]*-w[0]-r[0]*-w[2], r[0]*-w[1]-r[1]*-w[0]}; for(float&x:u)x=-x; if(u[2]<0) for(float&x:u)x=-x;
  float cx[3]={-.4f,-232,55}; int W=int(110/R),H=int(90/R); std::vector<float> z(W*H,1e9f); std::vector<int> id(W*H,-1);
  for(size_t k=0;k<t.size();k++){ F s[3][3]; for(int i=0;i<3;i++){ F*p=t[k].p+3*i; F o[3]={p[0]-cx[0],p[1]-cx[1],p[2]-cx[2]}; s[i][0]=(o[0]*r[0]+o[1]*r[1]+o[2]*r[2])/R+W/2.f; s[i][1]=(o[0]*u[0]+o[1]*u[1]+o[2]*u[2])/R+H/2.f; s[i][2]=o[0]*w[0]+o[1]*w[1]+o[2]*w[2]; }
   int x0=std::max(0,(int)ceilf(std::min({s[0][0],s[1][0],s[2][0]})-.5f)),x1=std::min(W-1,(int)floorf(std::max({s[0][0],s[1][0],s[2][0]})-.5f)),y0=std::max(0,(int)ceilf(std::min({s[0][1],s[1][1],s[2][1]})-.5f)),y1=std::min(H-1,(int)floorf(std::max({s[0][1],s[1][1],s[2][1]})-.5f)); double A=(double)(s[1][0]-s[0][0])*(s[2][1]-s[0][1])-(double)(s[2][0]-s[0][0])*(s[1][1]-s[0][1]); if(fabs(A)<1e-9) continue;
   for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ double px=x+.5,py=y+.5; double b=((px-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(py-s[0][1]))/A, g=((s[1][0]-s[0][0])*(py-s[0][1])-(px-s[0][0])*(s[1][1]-s[0][1]))/A; if(b<0||g<0||b+g>1) continue; float zz=s[0][2]+b*(s[1][2]-s[0][2])+g*(s[2][2]-s[0][2]); if(zz<z[y*W+x]-1e-4f){ z[y*W+x]=zz; id[y*W+x]=k; } } }
  std::vector<unsigned char> im(W*H*3,40); std::map<std::string,std::pair<int,std::vector<float>>> bad; int tot=0;
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ int k=id[y*W+x]; unsigned char*o=&im[((H-1-y)*W+x)*3]; if(k<0) continue; F*p=t[k].p; float e1[3]={p[3]-p[0],p[4]-p[1],p[5]-p[2]},e2[3]={p[6]-p[0],p[7]-p[1],p[8]-p[2]}; float N[3]={e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]}; float l=sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2])+1e-12f; float dt=(N[0]*w[0]+N[1]*w[1]+N[2]*w[2])/l; float zz=z[y*W+x]; float sx=(x+.5f-W/2.f)*R,sy=(y+.5f-H/2.f)*R; float P[3]; for(int i=0;i<3;i++) P[i]=cx[i]+r[i]*sx+u[i]*sy+w[i]*zz;
    float g=60+150*fabsf(dt); o[0]=o[1]=o[2]=g; bool own=t[k].id>=1000; bool in=P[0]>-40.6f&&P[0]<39.4f&&P[1]>-260.7f&&P[1]<-210.95f||P[0]>-30.1f&&P[0]<29.4f&&P[1]>-260.7f&&P[1]<-210.05f; bool back=dt>.02f&&own; bool low=!own&&in&&P[2]<46; if(back||low){ o[0]=255;o[1]=low?160:0;o[2]=0; tot++; char b[96]; snprintf(b,96,"%s id%d n(%.1f %.1f %.1f) x%d y%d z%d",low?"GROUND":"BACK",(int)t[k].id,N[0]/l+0.,N[1]/l+0.,N[2]/l+0.,(int)floorf(P[0]/6)*6,(int)floorf(P[1]/6)*6,(int)floorf(P[2]/3)*3); auto&m=bad[b]; m.first++; if(m.second.empty()) m.second={P[0],P[1],P[2]}; } }
  char nm[300]; snprintf(nm,300,"%s/h_%02d.ppm",v[2],n); FILE*g=fopen(nm,"wb"); fprintf(g,"P6 %d %d 255\n",W,H); fwrite(im.data(),1,im.size(),g); fclose(g);
  printf("== %d az %.0f el %.0f  bad %.2f m2\n",n,d.az,d.el,tot*R*R); std::vector<std::pair<int,std::string>> o; for(auto&b:bad){ char q[200]; snprintf(q,200,"%s  e.g. %.2f %.2f %.2f",b.first.c_str(),b.second.second[0],b.second.second[1],b.second.second[2]); o.push_back({b.second.first,q}); } std::sort(o.rbegin(),o.rend()); for(size_t k=0;k<o.size();k++) if(o[k].first*R*R>.03) printf("   %.2f m2 %s\n",o[k].first*R*R,o[k].second.c_str()); n++; } }
