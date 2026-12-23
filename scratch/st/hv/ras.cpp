// ras W H in.bin out.bin : z-buffer of smooth-shaded triangles seen through 3x4 matrices. in: int nv,nt,nc; float P[nv*3],N[nv*3]; int T[nt*3]; double M[nc*12]; out per camera: float nx,ny,nz,depth  (3x3 supersampled normals averaged)
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;
int main(int c,char**a){int W=atoi(a[1]),H=atoi(a[2]);FILE*f=fopen(a[3],"rb");int h[3];fread(h,4,3,f);vector<float>P(h[0]*3),N(h[0]*3);vector<int>T(h[1]*3);vector<double>M(h[2]*12);fread(P.data(),4,P.size(),f);fread(N.data(),4,N.size(),f);fread(T.data(),4,T.size(),f);fread(M.data(),8,M.size(),f);fclose(f);f=fopen(a[4],"wb");const int S=2;int w=W*S,g=H*S;
for(int q=0;q<h[2];q++){double*m=&M[q*12];vector<float>Z(w*g,1e9f),O(w*g*3,0.f);vector<double>X(h[0]*3);for(int i=0;i<h[0];i++){double r[3];for(int j=0;j<3;j++)r[j]=m[j*4]*P[i*3]+m[j*4+1]*P[i*3+1]+m[j*4+2]*P[i*3+2]+m[j*4+3];X[i*3]=r[0]/r[2]*S;X[i*3+1]=r[1]/r[2]*S;X[i*3+2]=r[2];}
for(int t=0;t<h[1];t++){int*k=&T[t*3];double*A=&X[k[0]*3],*B=&X[k[1]*3],*C=&X[k[2]*3];double d=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0]);if(fabs(d)<1e-12)continue;int x0=max(0.,floor(min({A[0],B[0],C[0]}))),x1=min(w-1.,ceil(max({A[0],B[0],C[0]}))),y0=max(0.,floor(min({A[1],B[1],C[1]}))),y1=min(g-1.,ceil(max({A[1],B[1],C[1]})));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){double px=x+.5,py=y+.5,u=((B[0]-px)*(C[1]-py)-(B[1]-py)*(C[0]-px))/d,v=((C[0]-px)*(A[1]-py)-(C[1]-py)*(A[0]-px))/d,e=1-u-v;if(u<-1e-6||v<-1e-6||e<-1e-6)continue;float z=u*A[2]+v*B[2]+e*C[2];int i=y*w+x;if(z<Z[i]){Z[i]=z;for(int j=0;j<3;j++)O[i*3+j]=u*N[k[0]*3+j]+v*N[k[1]*3+j]+e*N[k[2]*3+j];}}}
vector<float>R(W*H*4);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s[3]={0,0,0},z=1e9;int n=0;for(int b=0;b<S;b++)for(int e=0;e<S;e++){int i=(y*S+b)*w+x*S+e;if(Z[i]<1e8){n++;z=min(z,Z[i]);for(int j=0;j<3;j++)s[j]+=O[i*3+j];}}float*r=&R[(y*W+x)*4];r[0]=s[0]/max(n,1);r[1]=s[1]/max(n,1);r[2]=s[2]/max(n,1);r[3]=n*2>=S*S?z:0;}
fwrite(R.data(),4,R.size(),f);}fclose(f);}
