#include "treegrow.h"
#include <cstdio>
int main(){ char l[400]; while(fgets(l,400,stdin)){ Tree t; int q; float x,y,d; char s[200]; if(sscanf(l,"%d\t%f\t%f\t%f\t%[^\n]",&q,&x,&y,&d,s)!=5) continue; t.p={x,y,0}; t.dbh=d*.0254f; t.species=s; Stand a=stand(t); const Habit& h=H[a.s]; printf("%d %s %.2f %.1f %.1f %.1f\n",q,a.name.c_str(),a.k,(a.shape?a.shape->height:h.height)*a.k,(a.shape?a.shape->R:h.R)*a.k,(a.shape?a.shape->base:h.base)*a.k);} }
