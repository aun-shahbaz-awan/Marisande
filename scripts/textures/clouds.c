// Clouds for the sky dome. Each cloud field is ray-marched once and stored with the light it would
// receive from six directions, so the site can relight it for any hour of the day.
// gcc -O3 -march=native -fopenmp clouds.c -lm -o clouds && ./clouds fair out.raw
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N 128
#define W 2048
#define H 512
static float P[N][N][N], Wl[N][N][N];
static unsigned seed=7; static float rnd(){ seed=seed*1664525u+1013904223u; return (seed>>8)/16777216.f; }
static float lerp(float a,float b,float t){return a+(b-a)*t;} static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static void vnoise(float *dst,int f){ // tileable gradient noise at frequency f
  float *g=malloc(f*f*f*12); for(int i=0;i<f*f*f;i++){float z=2*rnd()-1,a=6.2831853f*rnd(),r=sqrtf(1-z*z);g[i*3]=r*cosf(a);g[i*3+1]=r*sinf(a);g[i*3+2]=z;}
  #pragma omp parallel for
  for(int z=0;z<N;z++)for(int y=0;y<N;y++)for(int x=0;x<N;x++){ float p[3]={x*(float)f/N,y*(float)f/N,z*(float)f/N}; int c[3];float q[3],s[3]; for(int k=0;k<3;k++){c[k]=(int)p[k];q[k]=p[k]-c[k];s[k]=q[k]*q[k]*q[k]*(q[k]*(q[k]*6-15)+10);} float v[8];
    for(int i=0;i<8;i++){int a=(c[0]+(i&1))%f,b=(c[1]+((i>>1)&1))%f,d=(c[2]+(i>>2))%f;float *h=g+3*(a+f*(b+f*d));v[i]=h[0]*(q[0]-(i&1))+h[1]*(q[1]-((i>>1)&1))+h[2]*(q[2]-(i>>2));}
    dst[x+N*(y+N*z)]=lerp(lerp(lerp(v[0],v[1],s[0]),lerp(v[2],v[3],s[0]),s[1]),lerp(lerp(v[4],v[5],s[0]),lerp(v[6],v[7],s[0]),s[1]),s[2]); } free(g);}
static void worley(float *dst,int f){ float *g=malloc(f*f*f*12); for(int i=0;i<f*f*f*3;i++)g[i]=rnd();
  #pragma omp parallel for
  for(int z=0;z<N;z++)for(int y=0;y<N;y++)for(int x=0;x<N;x++){ float p[3]={x*(float)f/N,y*(float)f/N,z*(float)f/N}; int c[3]={p[0],p[1],p[2]}; float m=9; for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int a=(c[0]+i+f)%f,b=(c[1]+j+f)%f,d=(c[2]+k+f)%f;float*h=g+3*(a+f*(b+f*d));float dx=c[0]+i+h[0]-p[0],dy=c[1]+j+h[1]-p[1],dz=c[2]+k+h[2]-p[2];float r=dx*dx+dy*dy+dz*dz;if(r<m)m=r;} dst[x+N*(y+N*z)]=1-cl(sqrtf(m),0,1);} free(g);}
static float samp(float (*T)[N][N],float x,float y,float z){ x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=N;y*=N;z*=N;int a=(int)x&(N-1),b=(int)y&(N-1),c=(int)z&(N-1);float u=x-(int)x,v=y-(int)y,w=z-(int)z;int A=(a+1)&(N-1),B=(b+1)&(N-1),C=(c+1)&(N-1);
  return lerp(lerp(lerp(T[c][b][a],T[c][b][A],u),lerp(T[c][B][a],T[c][B][A],u),v),lerp(lerp(T[C][b][a],T[C][b][A],u),lerp(T[C][B][a],T[C][B][A],u),v),w);}
// field settings, kilometres
static float base=1.1,top=3.0,cover=.42,dens=16,flat=1,scale=9,cirrus=.5; static int kind=0;
static float field(float x,float y,float z){ // y height
  float h=(y-base)/(top-base); if(h<0||h>1)return 0;
  float c=samp(P,x/(scale*4.1)+.13,.37,z/(scale*4.1))*.55+samp(P,x/(scale*1.35),.71,z/(scale*1.35)+.4)*.45; // weather
  float cov=cl(c*1.9+cover,0,1);
  float shape=samp(Wl,x/scale,y/scale*1.15,z/scale)*.62+samp(P,x/scale*1.0+.3,y/scale,z/scale)*.5+.18;
  float prof=sm(0,.08,h)*(1-sm(lerp(.25,1.,cov*flat),lerp(.45,1.25,cov*flat),h));
  float d=shape*prof-(1-cov)*1.02; if(d<=0)return 0;
  float det=samp(Wl,x/scale*3.7+.2,y/scale*3.7,z/scale*3.7)*.6+samp(Wl,x/scale*9.1,y/scale*9.1+.3,z/scale*9.1)*.4;
  d-= (1-d)*(1-d)*(h<.3?lerp(det,1-det,1-h/.3):1-det)*.34; return d>0?cl(d*2.4,0,1):0; }
int main(int c,char**v){ const char*k=v[1]; seed=strlen(k)*977+k[0]*31;
  if(k[0]=='g'){base=2.6;top=3.5;cover=.12;dens=6;scale=7;cirrus=.9;} // gulf: high, thin
  if(k[0]=='m'){base=1.1;top=3.0;cover=.22;dens=17;scale=7;cirrus=.6;} // mediterranean: fair-weather cumulus
  if(k[0]=='n'){base=.95;top=2.8;cover=.42;dens=15;scale=9;cirrus=.5;} // north: broken cloud
  if(k[0]=='h'){base=1.3;top=3.5;cover=.25;dens=15;scale=9;cirrus=.95;} // open sea, first scene
  float *t=malloc(N*N*N*4); float amp=1,s=0; memset(P,0,sizeof P); for(int o=0;o<5;o++){vnoise(t,4<<o);for(int i=0;i<N*N*N;i++)((float*)P)[i]+=t[i]*amp;s+=amp;amp*=.52;} for(int i=0;i<N*N*N;i++)((float*)P)[i]=((float*)P)[i]/s*1.6;
  amp=1;s=0;memset(Wl,0,sizeof Wl);for(int o=0;o<3;o++){worley(t,6<<o);for(int i=0;i<N*N*N;i++)((float*)Wl)[i]+=t[i]*amp;s+=amp;amp*=.5;}for(int i=0;i<N*N*N;i++)((float*)Wl)[i]/=s;
  const float D6[6][3]={{.94,.34,0},{-.94,.34,0},{0,.34,.94},{0,.34,-.94},{0,1,0},{0,-1,0}}; const float R=6360;
  float *out=calloc(W*H*8,4);
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ float vv=(j+.5f)/H,el=powf(vv,1.6f)*1.5707963f,az=(i+.5f)/W*6.2831853f; float ro=R+.02; float dx=cosf(el)*cosf(az),dy=sinf(el),dz=cosf(el)*sinf(az);
    float b=ro*dy; float t0=-b+sqrtf(b*b-(ro*ro-(R+base)*(R+base))),t1=-b+sqrtf(b*b-(ro*ro-(R+top)*(R+top))); float T=1,acc[6]={0},dist=0,wd=0; 
    if(t0<150){ if(t1>170)t1=170; float len=t1-t0; int n=(int)cl(len/.05f,70,240); float dt=len/n; unsigned r=(i*73856093u)^(j*19349663u); r=r*1664525u+1013904223u; float jt=(r>>8)/16777216.f;
      for(int q=0;q<n&&T>.01f;q++){ float tt=t0+(q+jt)*dt; float X=dx*tt,Y=ro+dy*tt,Z=dz*tt; float hh=sqrtf(X*X+Y*Y+Z*Z)-R; float d=field(X,hh,Z)*(1-sm(48,95,tt)); if(d<=.002f)continue; float sg=d*dens; float st=expf(-sg*dt);
        for(int l=0;l<6;l++){ float od=0,sp=.045f,pos=.02f; for(int m=0;m<6;m++){ float px=X+D6[l][0]*pos,py=hh+D6[l][1]*pos,pz=Z+D6[l][2]*pos; od+=field(px,py,pz)*sp; pos+=sp; sp*=1.75f;} od*=dens; float ms=expf(-od)*.62f+expf(-od*.28f)*.27f+expf(-od*.07f)*.11f; float pw=1-.55f*expf(-sg*.35f); acc[l]+=T*(1-st)*ms*pw*1.35f; }
        dist+=T*(1-st)*tt;wd+=T*(1-st); T*=st; } }
    // cirrus: thin streaks high above
    float tc=-b+sqrtf(b*b-(ro*ro-(R+8.5f)*(R+8.5f))); if(tc<260&&cirrus>0){ float X=dx*tc,Z=dz*tc; float u=X*.86f+Z*.5f,w=-X*.5f+Z*.86f; float wrp=samp(P,u/90,.2,w/60)*9; float a=samp(P,u/74+.1,.6,(w+wrp)/17)*.6f+samp(P,u/31,.3,(w+wrp)/6.5f)*.35f+samp(P,u/12,.9,(w+wrp)/2.2f)*.2f; float g=samp(P,u/150,.45,w/150+.2); float ca=cl((a*1.6f+g*1.1f)*1.1f-.12f,0,1)*cirrus*.55f*sm(300,120,tc); for(int l=0;l<6;l++)acc[l]+=T*ca*(l==5?.8f:.95f); dist+=T*ca*tc*.5f;wd+=T*ca;T*=1-ca; }
    float a=1-T; float*o=out+(j*W+i)*8; for(int l=0;l<6;l++)o[l]=a>1e-3f?acc[l]/a:.5f; o[6]=a; o[7]=wd>1e-4f?1-expf(-dist/wd/60.f):0; }
  FILE*f=fopen(v[2],"wb");fwrite(out,4,W*H*8,f);fclose(f);return 0;}
