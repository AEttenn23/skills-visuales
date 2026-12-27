#include <math.h>
#include <stdlib.h>
#include <string.h>
// malla: P[n*3] camara, G[n*4] = u(celda),v(celda),e(m),sombra ; col[R*C*3] led ; out[h*w*3], zb, cov
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
void ras(const float*P,const float*G,int mw,int mh,const float*col,int C,int R,float pitch,float fx,float cx,float cy,int w,int h,float*out,float*zb,float*em){
 for(int j=0;j<mh-1;j++)for(int i=0;i<mw-1;i++){int q[4]={j*mw+i,j*mw+i+1,(j+1)*mw+i+1,(j+1)*mw+i};
  for(int t=0;t<2;t++){int a=q[0],b=q[1+t],c=q[2+t];const float*p[3]={P+3*a,P+3*b,P+3*c};const float*g[3]={G+4*a,G+4*b,G+4*c};float X[3],Y[3],Z[3];
   int bad=0;for(int k=0;k<3;k++){if(p[k][2]<.2f||g[k][3]<0)bad=1;Z[k]=1/p[k][2];X[k]=fx*p[k][0]*Z[k]+cx;Y[k]=fx*p[k][1]*Z[k]+cy;}if(bad)continue;
   float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(ar)<1e-6f)continue;
   int x0=mx(0,floorf(mn(X[0],mn(X[1],X[2])))),x1=mn(w-1,ceilf(mx(X[0],mx(X[1],X[2]))));int y0=mx(0,floorf(mn(Y[0],mn(Y[1],Y[2])))),y1=mn(h-1,ceilf(mx(Y[0],mx(Y[1],Y[2]))));
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
    float l1=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))/ar,l2=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))/ar,l0=1-l1-l2;
    if(l0<-1e-4f||l1<-1e-4f||l2<-1e-4f)continue;float iz=l0*Z[0]+l1*Z[1]+l2*Z[2];int o=y*w+x;if(iz<=zb[o])continue;
    float A[4];for(int k=0;k<4;k++)A[k]=(l0*Z[0]*g[0][k]+l1*Z[1]*g[1][k]+l2*Z[2]*g[2][k])/iz;
    int ci=A[0],ri=A[1];if(ci<0)ci=0;if(ci>=C)ci=C-1;if(ri<0)ri=0;if(ri>=R)ri=R-1;
    float ex=A[0]; // en los costados los LED siguen el volumen
    float du=ex-floorf(ex)-.5f,dv=A[1]-floorf(A[1])-.5f,d=sqrtf(du*du+dv*dv);float dot=(.40f-d)/.10f;dot=dot<0?0:dot>1?1:dot;dot=.22f+1.75f*dot;
    zb[o]=iz;em[o]=A[2];for(int k=0;k<3;k++)out[3*o+k]=col[3*(ri*C+ci)+k]*dot*A[3]+.006f;}}}
}
void quads(const float*Q,const float*c,int n,float fx,float cx,float cy,int w,int h,float*out,float*al,const float*zb){ // Q: 4 vert x 3
 for(int i=0;i<n;i++){float X[4],Y[4],z=0;int bad=0;for(int k=0;k<4;k++){const float*p=Q+12*i+3*k;if(p[2]<.15f)bad=1;X[k]=fx*p[0]/p[2]+cx;Y[k]=fx*p[1]/p[2]+cy;z+=p[2]/4;}if(bad)continue;
  float s=0;for(int k=0;k<4;k++){int m=(k+1)&3;s+=X[k]*Y[m]-X[m]*Y[k];}s=s<0?-1:1;
  int x0=1e9,x1=-1,y0=1e9,y1=-1;for(int k=0;k<4;k++){if(X[k]<x0)x0=X[k];if(X[k]>x1)x1=X[k]+1;if(Y[k]<y0)y0=Y[k];if(Y[k]>y1)y1=Y[k]+1;}
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>w-1)x1=w-1;if(y1>h-1)y1=h-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){int in=1;for(int k=0;k<4;k++){int m=(k+1)&3;if(s*((X[m]-X[k])*(y+.5f-Y[k])-(Y[m]-Y[k])*(x+.5f-X[k]))<0){in=0;break;}}
   int o=y*w+x;if(!in||1/z<zb[o])continue;al[o]=1;for(int k=0;k<3;k++)out[3*o+k]=c[3*i+k];}}
}
