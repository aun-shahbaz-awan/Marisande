"""Wake of a 200 m ship at 18 knots (Kelvin's formula) plus foam maps."""
import numpy as np, numba as nb, os, sys, math
from PIL import Image
from scipy.ndimage import gaussian_filter
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here+'/../model'); out=here+'/../../public/t'
from hull import hb
W,H=2048,512; X0,X1,Z1=-700.,130.,150.
x=X0+(np.arange(W)+.5)/W*(X1-X0); z=(np.arange(H)+.5)/H*Z1
k0=9.81/9.3**2
@nb.njit(parallel=True,fastmath=True)
def kelvin(x,z,xs,damp,n=700):
    o=np.zeros((len(z),len(x)),np.float32); th=(np.arange(n)+.5)/n*math.pi-math.pi/2; c=np.cos(th); s=np.sin(th); k=k0/c**2; A=np.exp(-k*damp)/c**1.5
    for j in nb.prange(len(z)):
        for i in range(len(x)):
            d=xs-x[i]
            if d<=-6: continue
            v=0.
            for q in range(n):
                p=k[q]*(d*c[q]+z[j]*s[q]); v+=A[q]*math.sin(p)
            o[j,i]=v/n
    return o
h=kelvin(x,z,92.,2.6)*1.0-kelvin(x,z,-90.,3.4)*.8
XX,ZZ=np.meshgrid(x,z); wedge=np.clip((np.maximum(97-XX,0)*.42+7-ZZ)/8,0,1); far=np.clip((XX-X0)/120,0,1)*np.clip((Z1-ZZ)/30,0,1)
h=h*wedge*far; h*=.85/np.percentile(np.abs(h[:, x>-300]),99.6)
b=np.where((x>-101)&(x<97.2),hb(np.clip(x,-101,97.2),np.zeros_like(x)),0)[None]; d=ZZ-b; on=(XX<97)
s=np.maximum(97-XX,0) # distance behind the stem
bow=np.exp(-np.maximum(d,0)/(1.0+s*.035))*np.exp(-s/70)*1.25*on*(XX>-100)
crest=np.exp(-((d-s*.17)/(1.0+s*.03))**2)*np.exp(-s/52)*.95*on*np.clip(s/4,0,1)
sidef=np.exp(-np.maximum(d,0)/2.2)*.42*on*(XX>-101)
a=np.maximum(-100-XX,0); wd=10.5+.36*a**.72; core=np.clip((wd-ZZ)/(2+a*.012),0,1)*(XX<-100); edge=np.exp(-((ZZ-wd)/(1.6+a*.02))**2)*(XX<-100)
stern=core*(1.0*np.exp(-a/150)+.30*np.exp(-a/420))+edge*.55*np.exp(-a/230)
foam=np.clip(bow+crest+sidef*(1-np.clip(bow,0,1))+stern,0,1)*far
# bow wave stands up against the plating
h+=(np.exp(-((s-9)/9)**2)*1.5*np.exp(-np.maximum(d,0)/3.2)-np.exp(-((s-44)/26)**2)*.12*np.exp(-np.maximum(d,0)/7))*on
flat=np.clip(core*np.exp(-a/500)*.8,0,.78)*far; inside=((ZZ<b-.35)&(XX>-100.8)&(XX<96.6))
B=gaussian_filter(flat,2); B=np.where(inside,1,np.minimum(B,.72))
e=lambda v:(np.clip(v,0,1)*255+.5).astype(np.uint8)[::-1]
Image.fromarray(e(gaussian_filter(h,.7)/5+.5)).save(out+'/wake-h.webp',quality=94,method=6); Image.fromarray(np.stack([e(foam),e(foam),e(foam)],-1)).save(out+'/wake-f.webp',quality=88,method=6); Image.fromarray(e(B)).save(out+'/wake-b.png',optimize=True)
# lace-like foam, tileable
rng=np.random.default_rng(5); S=1024
def worl(n,seed,p2=False):
    r=np.random.default_rng(seed); pts=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+r.random((n*n,2)))/n
    from scipy.spatial import cKDTree
    al=np.concatenate([pts+np.array([i,j]) for i in(-1,0,1) for j in(-1,0,1)]); g=(np.stack(np.meshgrid(np.arange(S),np.arange(S)),-1)+.5)/S
    w=np.stack([fbm(S,seed+9,3),fbm(S,seed+10,3)],-1)*.035; q,_=cKDTree(al).query(((g+w)%1).reshape(-1,2),k=2); return ((q[:,1]-q[:,0])*n).reshape(S,S)
def fbm(S,seed,b0=4,octs=7,g=.55):
    r=np.random.default_rng(seed); o=np.zeros((S,S)); a=1
    fx=np.fft.fftfreq(S)*S; k=np.hypot(*np.meshgrid(fx,fx)); n=np.fft.fft2(r.standard_normal((S,S))); f=np.where(k>0,1/np.maximum(k,b0)**1.75,0); o=np.real(np.fft.ifft2(n*f)); return (o-o.mean())/o.std()
a=1-np.clip(worl(9,1)*2.2,0,1); b2=1-np.clip(worl(22,2)*2.0,0,1); c=1-np.clip(worl(52,3)*1.7,0,1); n=fbm(S,4)
f=np.clip(a*.55+b2*.42+c*.35+n*.16-.12,0,1.2)/1.1
Image.fromarray(e(f)).save(out+'/foam.webp',quality=80,method=6)
# caustics for pools
t=np.zeros((S//2,S//2)); S=512; c1=worl(7,11);c2=worl(8,12); Image.fromarray(e(np.clip((1-np.clip(np.minimum(c1,c2)*3.2,0,1))**2.2,0,1))).save(out+'/caustic.webp',quality=80,method=6)
print('water maps done')
