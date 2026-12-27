#include <math.h>
void tri(const float*P,const int*T,int nt,float f,float cx,float cy,int w,int h,float*zb,float*pos){
 for(int i=0;i<nt;i++){const float*p[3]={P+3*T[3*i],P+3*T[3*i+1],P+3*T[3*i+2]};float X[3],Y[3],Z[3];int bad=0;for(int k=0;k<3;k++){if(p[k][2]<.1f)bad=1;Z[k]=1/p[k][2];X[k]=f*p[k][0]*Z[k]+cx;Y[k]=f*p[k][1]*Z[k]+cy;}if(bad)continue;
  float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(ar)<1e-7f)continue;
  int x0=fmaxf(0,floorf(fminf(X[0],fminf(X[1],X[2])))),x1=fminf(w-1,ceilf(fmaxf(X[0],fmaxf(X[1],X[2])))),y0=fmaxf(0,floorf(fminf(Y[0],fminf(Y[1],Y[2])))),y1=fminf(h-1,ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float a=x+.5f,b=y+.5f,l1=((a-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(b-Y[0]))/ar,l2=((X[1]-X[0])*(b-Y[0])-(a-X[0])*(Y[1]-Y[0]))/ar,l0=1-l1-l2;if(l0<-1e-3f||l1<-1e-3f||l2<-1e-3f)continue;
   float z=l0*Z[0]+l1*Z[1]+l2*Z[2];int o=y*w+x;if(z<=zb[o])continue;zb[o]=z;for(int k=0;k<3;k++)pos[3*o+k]=(l0*Z[0]*p[0][k]+l1*Z[1]*p[1][k]+l2*Z[2]*p[2][k])/z;}}
}
