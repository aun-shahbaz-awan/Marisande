"""Every wood, stone and cloth in the ship, made here. All tile. Colour maps are neutral enough
to be tinted by the site; height becomes the normal map; roughness goes in the alpha-free r map."""
import numpy as np, os, sys, math
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
here=os.path.dirname(os.path.abspath(__file__)); out=here+'/../../public/t'; os.makedirs(out,exist_ok=True)
def noise(S,seed,p=1.75,b0=3,ax=1,ay=1,hi=None):
    """tileable filtered noise; ax, ay stretch it"""
    r=np.random.default_rng(seed); f=np.fft.fftfreq(S)*S; X,Y=np.meshgrid(f*ax,f*ay); k=np.hypot(X,Y); F=np.where(k>0,1/np.maximum(k,b0)**p,0)
    if hi: F*=np.exp(-(k/hi)**2)
    o=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((S,S)))*F)); return (o-o.mean())/o.std()
def hx(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def ramp(v,cols,pos=None):
    c=np.array([hx(q) for q in cols]); pos=np.linspace(0,1,len(c)) if pos is None else pos; v=np.clip(v,0,1); return np.stack([np.interp(v,pos,c[:,i]) for i in range(3)],-1)
def normal(h,k): # k: strength in pixels of height
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k/2; n=np.stack([-gx,gy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5
def save(n,a,q=84): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{out}/{n}.webp',quality=q,method=6)
def grain(S,seed,stretch=26,rings=1.0):
    """veneer: grain runs along x"""
    w=noise(S,seed,1.9,2,ax=.9*3,ay=.45*.6); y=np.linspace(0,1,S,endpoint=False)[:,None]*np.ones((1,S))
    r=np.sin((y*2*np.pi*round(9*rings)+w*1.5))*.5+.5; fine=noise(S,seed+1,1.05,8,ax=stretch,ay=1); pore=noise(S,seed+2,.6,30,ax=stretch*1.6,ay=1)
    return r,fine,pore
want=set(sys.argv[1:])
def do(n): return not want or n in want
S=1024
if do('walnut'):
    r,f,p=grain(S,11); v=.42+.26*(r-.5)+.13*f; c=ramp(v,['#2a1710','#4a2c1c','#6d452c','#8a5f3e']); c*=(1-.16*np.clip(p-1.1,0,1.5))[...,None]; save('walnut',c); save('walnut-n',normal(f*.25-np.clip(p-1,0,2)*.5,.7),80)
if do('oak'):
    r,f,p=grain(S,21,22,.8); v=.52+.2*(r-.5)+.11*f; c=ramp(v,['#94744f','#b3936a','#cdb189','#dcc6a3']); c*=(1-.15*np.clip(p-1,0,1.5))[...,None]; save('oak',c); save('oak-n',normal(f*.25-np.clip(p-1,0,2)*.6,.8),80)
if do('ebony'):
    r,f,p=grain(S,31,30,1.6); v=.35+.36*(r-.5)+.12*f; save('ebony',ramp(v,['#15100e','#241a16','#3a2a22','#57412f']))
def planks(S,n,seed,cols,gap,gapc,stretch=18,ends=True,var=.10):
    """boards along x, n across; the whole tile is square"""
    rng=np.random.default_rng(seed); H=np.ones((S,S)); C=np.zeros((S,S,3)); G=np.zeros((S,S)); w=S//n; r,f,p=grain(S,seed,stretch); bumps=np.zeros((S,S))
    for i in range(n):
        o=rng.integers(0,S); cut=rng.integers(0,S); c2=(cut+S//2+rng.integers(-S//8,S//8))%S; sl=slice(i*w,(i+1)*w)
        rr=np.roll(np.roll(r,o,1),rng.integers(0,S),0)[sl];ff=np.roll(np.roll(f,o,1),rng.integers(0,S),0)[sl];pp=np.roll(p,o,1)[sl]
        for k,(a,b) in enumerate(((cut,c2),(c2,cut))):
            m=np.zeros(S,bool); 
            if a<b: m[a:b]=1
            else: m[a:]=1;m[:b]=1
            t=rng.normal(0,var); C[sl][:,m]=(ramp(.5+t+.2*(rr-.5)+.10*ff,cols)*(1-.12*np.clip(pp-1,0,2))[...,None])[:,m]
        bumps[sl]=ff*.22
        G[i*w:i*w+gap]=1
        if ends:
            for q in (cut,c2): G[sl,q:q+gap]=1
    g=gaussian_filter(G,.6,mode='wrap'); C=C*(1-g[...,None])+hx(gapc)*g[...,None]; return C,normal(bumps-gaussian_filter(G,1,mode='wrap')*3.2,1.0),g
if do('teak'):
    C,Nn,g=planks(S,12,41,['#8d6a45','#a98459','#c19c6e','#cfae83'],5,'#1c1a17'); save('teak',C,86); save('teak-n',Nn,82)
if do('parquet'):
    C,Nn,g=planks(S,8,51,['#5a3a25','#7a5236','#96694a','#a97c59'],2,'#20140d',26); save('parquet',C,86); save('parquet-n',Nn,82)
def marble(seed,basec,vein,amt=1.0,scale=1.0):
    a=noise(S,seed,1.9,2);b=noise(S,seed+1,1.8,2);d=noise(S,seed+2,1.5,4); 
    def ridge(n,w): return np.exp(-np.abs(n)/w)
    v=ridge(a+.22*d,.05)*np.clip(b*.6+.55,0,1)+ridge(b*1.1+.3*d-.4,.028)*.6*np.clip(a*.6+.5,0,1)+ridge(noise(S,seed+3,1.6,6)+.3*d,.03)*.22
    cloud=.5+.16*noise(S,seed+4,1.9,2)+.05*d; C=ramp(cloud,basec); v=np.clip(v*amt,0,1)[...,None]; return C*(1-v)+hx(vein)*v
if do('marble'): save('marble',marble(61,['#cfcabd','#e2ded3','#efece4'],'#8b8577',.62),86)
if do('marble-green'): save('marble-green',marble(71,['#0f2a26','#1d443d','#2e5f54'],'#a9c2b2',.72),86)
if do('travertine'):
    a=noise(S,81,1.6,2,ax=5,ay=.7);b=noise(S,82,1.0,6,ax=7,ay=1);h=np.clip(noise(S,83,1.3,14,ax=3,ay=1)-1.9,0,1.5); C=ramp(.5+.17*a+.08*b,['#a99b83','#c6b99f','#d8ccb4','#e5dcc8']); C*=(1-.5*np.clip(h,0,1))[...,None]; save('travertine',C,85); save('travertine-n',normal(-h*4+b*.12,.9),80)
if do('terrazzo'):
    rng=np.random.default_rng(91); from scipy.spatial import cKDTree
    n=52; pts=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+rng.random((n*n,2)))/n; al=np.concatenate([pts+np.array([i,j]) for i in(-1,0,1) for j in(-1,0,1)]); g=(np.stack(np.meshgrid(np.arange(S),np.arange(S)),-1)+.5)/S; q,ix=cKDTree(al).query(g.reshape(-1,2),k=2); ed=((q[:,1]-q[:,0])*n).reshape(S,S); ix=(ix[:,0]%(n*n)).reshape(S,S); pal=np.array([hx(h) for h in ('#efece3','#d9d2c2','#1f4a44','#b98a4e','#8d9a93','#c9b79a','#5d6a64')]); pc=pal[rng.choice(7,n*n,p=[.3,.2,.12,.08,.12,.12,.06])]; keep=rng.random(n*n)<.72; thr=.16+rng.random(n*n)*.35
    C=np.ones((S,S,3))*hx('#dcd8cc')*(1+.02*noise(S,92,1)[...,None]); m=(keep[ix]&(ed>thr[ix]))[...,None]; m=gaussian_filter(m.astype(float),(.5,.5,0),mode='wrap'); C=C*(1-m)+pc[ix]*m; save('terrazzo',C,86)
def weave(n,seed,irregular=.12,twill=False):
    y,x=np.mgrid[0:S,0:S]/S*n; j=noise(S,seed,1.2,20)*irregular; u=np.sin(np.pi*(x+j)*2);v=np.sin(np.pi*(y+j)*2)
    if twill: a=np.sin(np.pi*2*(x+y)*.5+j); return np.abs(a)*.7+.3*np.abs(np.sin(np.pi*x*2))*np.abs(np.sin(np.pi*y*2))
    ck=((np.floor(x)+np.floor(y))%2); wx=np.abs(np.sin(np.pi*(x+j*.4)))**.6; wy=np.abs(np.sin(np.pi*(y+j*.4)))**.6; return np.where(ck>0,wy*(.6+.4*wx),wx*(.6+.4*wy))
if do('linen'):
    h=weave(96,101,.22); t=noise(S,102,.9,10,ax=20,ay=1)*.5+noise(S,103,.9,10,ax=1,ay=20)*.5; save('linen',np.repeat((.86+.10*(h-.6)+.045*t)[...,None],3,-1),80); save('linen-n',normal(h*1.1+t*.35,1.5),78)
if do('boucle'):
    a=noise(S,111,.9,26,hi=120); b=noise(S,112,1.2,10); h=np.abs(a); save('boucle',np.repeat((.80+.12*(h-.8)+.03*b)[...,None],3,-1),80); save('boucle-n',normal(gaussian_filter(h,1.2,mode='wrap')*3.4,1.0),78)
if do('velvet'):
    a=noise(S,121,1.5,3); b=noise(S,122,.3,60); save('velvet',np.repeat((.82+.055*a+.03*b)[...,None],3,-1),78); save('velvet-n',normal(b*.35,.7),72)
if do('leather'):
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(131); n=86; pts=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+rng.random((n*n,2)))/n; al=np.concatenate([pts+np.array([i,j]) for i in(-1,0,1) for j in(-1,0,1)]); g=(np.stack(np.meshgrid(np.arange(S),np.arange(S)),-1)+.5)/S; q,_=cKDTree(al).query(g.reshape(-1,2),k=2); e=np.clip((q[:,1]-q[:,0])*n*2.4,0,1).reshape(S,S)**.6; save('leather',np.repeat((.82+.10*(e-.7)+.03*noise(S,132,1.6,3))[...,None],3,-1),80); save('leather-n',normal(gaussian_filter(e,1,mode='wrap')*2.0,.9),76)
def tuft(seed,n=150): h=noise(S,seed,.4,50,hi=260); return h
def carpet(name,seed,col):
    h=tuft(seed); C=col*(1+.10*np.clip(h,-2,2)+.03*noise(S,seed+1,1.6,3))[...,None]; save(name,C,84)
if do('carpet'):
    # corridors: rows of wing shapes, tone on tone
    y,x=np.mgrid[0:S,0:S]/S; n=4; X=x*n; Y=y*n*2; row=np.floor(Y); X=X+.5*(row%2); u=(X%1)-.5; v=(Y%1); a=np.abs(u)*2; e1=v-(.18+.62*a**1.35); e2=v-(.02+.46*a**1.2); w=np.clip(np.minimum(-e1,e2)*40+.5,0,1); w2=np.clip((.055-np.abs(v-(.30+.62*a**1.35)))*60,0,1)*(a<.9)
    C=hx('#17413d')*np.ones((S,S,3)); C=C*(1-w[...,None])+hx('#2c5f57')*w[...,None]; C=C*(1-w2[...,None])+hx('#c79a55')*w2[...,None]*.9+C*w2[...,None]*.1; carpet('carpet',141,C); save('carpet-n',normal(tuft(141)*.7,1.0),74)
if do('carpet-room'):
    y,x=np.mgrid[0:S,0:S]/S; s=np.sin(2*np.pi*(y*14+.05*np.sin(2*np.pi*x*3)))*.5+.5; C=ramp(.5+.35*(s-.5),['#a79c86','#bdb29b','#d0c6b0']); carpet('carpet-room',151,C)
if do('carpet-theatre'):
    y,x=np.mgrid[0:S,0:S]/S; C=hx('#5b1f1c')*np.ones((S,S,3)); 
    for k in range(3):
        d=np.abs(((x*6+k/3+.12*np.sin(2*np.pi*(y*3+k/3)))%1)-.5); m=np.clip((.035-d)*90,0,1)[...,None]; C=C*(1-m)+hx(['#8a3a2c','#c08a4a','#3f1412'][k])*m
    carpet('carpet-theatre',161,C)
if do('rattan'):
    y,x=np.mgrid[0:S,0:S]/S*24; ck=((np.floor(x)+np.floor(y))%2); a=np.abs(np.sin(np.pi*x));b=np.abs(np.sin(np.pi*y)); h=np.where(ck>0,b**.5*(.55+.45*a),a**.5*(.55+.45*b)); st=np.where(ck>0,np.sin(y*np.pi*6),np.sin(x*np.pi*6))*.08; save('rattan',ramp(.15+.7*h+st+.05*noise(S,171,1),['#4a3320','#8a6540','#b48f60','#cfae80']),82); save('rattan-n',normal(h*5,1.1),78)
if do('plate'):
    # hull plating: welded seams and very slight unevenness
    y,x=np.mgrid[0:S,0:S]/S; h=np.zeros((S,S)); w=2.2/S
    for k in range(4): h-=np.exp(-((y-(k+.5)/4)/w)**2)*.5
    for k in range(4):
        xo=((np.array([.12,.61,.33,.86]))[k]); b=(y>=k/4+.125)&(y<k/4+.375) if k<3 else ((y>=.875)|(y<.125)); h-=np.exp(-((x-xo)/w)**2)*.5*b
    save('plate-n',normal(h*1.5+noise(S,181,2.1,2)*1.3,1.0),84)
if do('plaster'): save('plaster-n',normal(noise(S,191,1.1,10)*.5,.9),72)
if do('tile'):
    # small glazed tiles, pool and spa
    n=16; y,x=np.mgrid[0:S,0:S]/S*n; rng=np.random.default_rng(201); t=rng.normal(0,1,(n,n)); ix=np.floor(x).astype(int);iy=np.floor(y).astype(int); u=np.minimum((x%1),1-(x%1));v=np.minimum((y%1),1-(y%1)); e=np.clip(np.minimum(u,v)/.05,0,1); C=ramp(.5+.16*t[iy,ix]+.05*noise(S,202,1.6,3),['#0d4340','#1c6660','#2f8a80','#58aa9c'])*e[...,None]+hx('#cfd3c8')*(1-e[...,None]); save('tile',C,84); tl=rng.normal(0,.35,(n,n,2)); h=gaussian_filter(e,2,mode='wrap')*3+(tl[iy,ix,0]*((x%1)-.5)+tl[iy,ix,1]*((y%1)-.5))*1.5; save('tile-n',normal(h,1.0),80)
if do('sand'): save('sand-n',normal(noise(S,211,1.0,12)*.8,1),72)
if do('water'): save('ripple-n',normal(noise(S,221,2.0,5,hi=90)*4.5+noise(S,222,1.6,14,hi=140)*1.1,1.0),84)
if do('brushed'): save('brushed-n',normal(noise(S,231,.4,20,ax=60,ay=1)*.4,.8),72)
if do('rock'):
    a=noise(S,241,1.5,4);b=noise(S,242,1.4,6,ax=.5,ay=2.2); save('rock',np.repeat((.62+.13*a+.09*b)[...,None],3,-1),80); save('rock-n',normal((a+b)*2.6,1.2),80)
print('surfaces done',sum(os.path.getsize(out+'/'+f) for f in os.listdir(out))//1024,'KB')
