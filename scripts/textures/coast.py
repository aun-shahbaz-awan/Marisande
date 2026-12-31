"""Coastlines: heights shaped by noise, then worn down by running water. Each strip is 9 km long,
2.7 km deep and joins up end to end, so the ship can sail past it for ever."""
import numpy as np, numba as nb, json, os, sys, math
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
here=os.path.dirname(os.path.abspath(__file__)); out=here+'/../../public/t'
NX,NZ=1024,320; LX,LZ=9000.,2700.; dx=LX/NX; dz=LZ/NZ
def fbm(seed,lam,H=.95,octs=9,ridged=False,az=1.0,warp=0):
    """periodic along x"""
    r=np.random.default_rng(seed); M=NZ*2; fx=np.fft.fftfreq(NX,d=dx)[None]; fz=np.fft.fftfreq(M,d=dz)[:,None]*az; k=np.hypot(fx,fz)
    if not ridged: F=np.where(k>0,1/np.maximum(k,1/lam)**(1+H),0); o=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((M,NX)))*F))[:NZ]; return (o-o.mean())/o.std()
    s=0;a=1;w=1;l=lam
    for i in range(octs):
        if l<2.2*dx: break
        F=np.exp(-((np.log(np.maximum(k,1e-9)*l))/.42)**2)*(k>0); o=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((M,NX)))*F))[:NZ]; o=o/o.std(); q=(1-np.minimum(np.abs(o)*.62,1))**2; s=s+q*a*w; w=np.clip(q*1.7,0,1); a*=.52; l*=.5
    return s
@nb.njit(fastmath=True)
def erode(h,n,seed,dx,rain=1.0,cap=6.0,dep=.28,ero=.34,evap=.012,life=70):
    np.random.seed(seed); H,W=h.shape; flow=np.zeros_like(h)
    for _ in range(n):
        x=np.random.random()*(W-1); y=1+np.random.random()*(H-3); vx=0.;vy=0.;v=1.;w=1.;s=0.
        for t in range(life):
            i=int(x);j=int(y);u=x-i;q=y-j;i1=(i+1)%W;i0=i%W
            a=h[j,i0];b=h[j,i1];c=h[j+1,i0];d=h[j+1,i1]; gx=(b-a)*(1-q)+(d-c)*q; gy=(c-a)*(1-u)+(d-b)*u; z=a*(1-u)*(1-q)+b*u*(1-q)+c*(1-u)*q+d*u*q
            vx=vx*.30-gx*.70; vy=vy*.30-gy*.70; L=math.sqrt(vx*vx+vy*vy)
            if L<1e-9: break
            vx/=L;vy/=L; nx=x+vx;ny=y+vy
            if ny<1 or ny>=H-2: break
            nx=nx%W; ii=int(nx);jj=int(ny);uu=nx-ii;qq=ny-jj;k0=ii%W;k1=(ii+1)%W; nz=h[jj,k0]*(1-uu)*(1-qq)+h[jj,k1]*uu*(1-qq)+h[jj+1,k0]*(1-uu)*qq+h[jj+1,k1]*uu*qq; dh=nz-z
            C=max(-dh,.02)*v*w*cap
            if s>C or dh>0: m=min(dh,s) if dh>0 else (s-C)*dep; s-=m; h[j,i0]+=m*(1-u)*(1-q);h[j,i1]+=m*u*(1-q);h[j+1,i0]+=m*(1-u)*q;h[j+1,i1]+=m*u*q
            else: m=min((C-s)*ero,-dh); s+=m; h[j,i0]-=m*(1-u)*(1-q);h[j,i1]-=m*u*(1-q);h[j+1,i0]-=m*(1-u)*q;h[j+1,i1]-=m*u*q
            flow[j,i0]+=w; v=math.sqrt(max(0.,v*v-dh*.35)); w*=1-evap; x=nx;y=ny
            if w<.01 or nz<-6: break
    return flow
hx=lambda s:np.array([(int(s[i:i+2],16)/255) for i in(1,3,5)])
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mix(a,b,m): return a*(1-m[...,None])+b*m[...,None]
Z=(np.arange(NZ)+.5)[:,None]*dz*np.ones((1,NX)); XX=(np.arange(NX)+.5)[None]*dx*np.ones((NZ,1))
def build(kind):
    s={'fjord':11,'fjordwide':22,'cliffs':33,'white':44,'harbour':55,'arid':66,'dunes':77,'islets':88,'skyline':99}[kind]; town=[]; rng=np.random.default_rng(s)
    n1=fbm(s,1500);n2=fbm(s+1,420);n3=fbm(s+2,160); rd=fbm(s+3,1900,ridged=True)
    if kind=='fjord': base=sst(-60,820,Z)*1020+sst(500,2600,Z)*420; bay=120*n1; h=(sst(-40,860,Z+bay)**.82)*980+sst(600,2600,Z)*380; h=h*(.62+.40*rd)+n2*32*sst(0,300,Z); h-=22; ne=170000
    if kind=='fjordwide': h=sst(0,2000,Z+260*n1)*470*(.35+.62*rd)+n2*16-9+26*sst(.1,1.3,n1); ne=110000
    if kind=='cliffs': edge=Z+150*n1+40*n2; h=sst(-6,46,edge)*(86+26*n1)+sst(60,2300,edge)*760*(.40+.55*rd)+n2*10*sst(30,200,edge)-7; ne=110000
    if kind=='white': edge=Z+170*n1+36*n2; h=sst(-10,260,edge)**.75*(255+34*n1)+sst(300,1800,edge)*40*n1-7+n3*5; h=np.where(edge>330,h-sst(330,2500,edge)*150,h); ne=90000
    if kind=='harbour': edge=Z+90*n1; h=sst(0,20,edge)*4.5+sst(60,1500,edge)*125*(.6+.34*rd+.2*n1)+n2*3*sst(60,300,edge)-3; ne=40000
    if kind=='arid': edge=Z+230*n1+50*n2; h=sst(-20,1500,edge)**.7*620*(.34+.72*rd)+n2*24*sst(0,300,edge)-12; ne=190000
    if kind=='dunes': edge=Z+150*n1; h=sst(-30,120,edge)*3.2+sst(90,900,edge)*18*(.7+.4*n2)+sst(900,2600,edge)*70*(.3+.6*rd)-1.6+n3*.6; ne=12000
    if kind=='islets': h=sst(.35,1.6,n1+.35*n2-np.abs(Z-1000)/1500)*230*(.55+.5*rd)-10; ne=60000
    if kind=='skyline': edge=Z+40*n1; h=sst(-8,10,edge)*4.4-2.2+.3*n2; ne=0
    h=h.astype(np.float64); flow=np.zeros_like(h)
    if ne: h/=dx; flow=erode(h,ne,s,dx); h*=dx
    h=gaussian_filter(h,.6,mode=('nearest','wrap')); gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*dx); gz=np.gradient(h,dz,axis=0); slope=np.hypot(gx,gz); fl=np.log1p(gaussian_filter(flow,.7,mode=('nearest','wrap')))
    # light reaching each point from the open sky
    ao=np.ones_like(h)
    for r in (2,5,11,23): ao-=np.clip((gaussian_filter(h,r,mode=('nearest','wrap'))-h)/(r*dx)*.95,0,.30)
    ao=np.clip(ao,.30,1.1)
    # upsample for the colour map
    U=2; up=lambda a:zoom(np.pad(a,((0,0),(4,4)),'wrap'),U,order=1)[:,4*U:-4*U]; Hh,Sl,Fl,Ao=up(h),up(slope),up(fl),up(ao); g1=rng.standard_normal(Hh.shape); f1=gaussian_filter(g1,1.1,mode='wrap')*2.2; f2=gaussian_filter(rng.standard_normal(Hh.shape),5,mode='wrap')*9; f3=gaussian_filter(rng.standard_normal(Hh.shape),(1,9),mode='wrap')*5
    if kind in('fjord','fjordwide'):
        rock=mix(hx('#4c5050')*np.ones(Hh.shape+(3,)),hx('#777a76'),np.clip(.5+.35*f3+.2*f2,0,1)); grass=mix(hx('#3f5228')*np.ones(Hh.shape+(3,)),hx('#66703a'),np.clip(.5+.4*f2,0,1)); tree=mix(hx('#16241a')*np.ones(Hh.shape+(3,)),hx('#2b3d25'),np.clip(.5+.5*f1,0,1))
        C=mix(rock,grass,(1-sst(.75,1.35,Sl+.15*f2))*(1-sst(620,900,Hh+90*f2))); C=mix(C,tree,(1-sst(.95,1.75,Sl+.25*f1))*(1-sst(360,560,Hh+80*f2+30*f1))*sst(3,14,Hh)); C=mix(C,hx('#e9eef0')*np.ones(3),sst(690,900,Hh+70*f2+30*f1)*(1-sst(1.0,1.9,Sl))*(.94)); C=mix(C,hx('#8a8a80')*np.ones(3),(1-sst(1,5,Hh+f1))*.8)
        if kind=='fjord': # waterfalls: the strongest streams on the steepest rock
            wf=sst(3.7,5.0,Fl)*sst(.7,1.3,Sl)*sst(20,90,Hh); C=mix(C,hx('#e4ebee')*np.ones(3),np.clip(wf*1.3,0,.95))
    elif kind in('cliffs','harbour','islets'):
        rock=mix(hx('#8f8371')*np.ones(Hh.shape+(3,)),hx('#c4b79d'),np.clip(.5+.35*f3+.2*f2,0,1)); mac=mix(hx('#3c4a2a')*np.ones(Hh.shape+(3,)),hx('#7d7c4c'),np.clip(.45+.4*f2+.2*f1,0,1)); C=mix(rock,mac,(1-sst(.62,1.25,Sl+.15*f2))*(.95 if kind!='islets' else .62)); C=mix(C,hx('#253219')*np.ones(3),sst(.6,1.4,f1+.5*f2)*(1-sst(.7,1.1,Sl))*.75); C=mix(C,hx('#d2c8b0')*np.ones(3),(1-sst(.6,3.5,Hh+f1))*.8)
    elif kind=='white':
        band=np.sin(Hh/9.5+1.2*f2+.4*f3)*.5+.5; rock=mix(hx('#3b2c27')*np.ones(Hh.shape+(3,)),hx('#7a5443'),band); rock=mix(rock,hx('#a08d78')*np.ones(3),sst(.55,.9,np.sin(Hh/31+f2)*.5+.5)*.5); C=mix(rock,hx('#8d8158')*np.ones(3),(1-sst(.35,.8,Sl))*sst(120,200,Hh)*.8); C=mix(C,hx('#6d6458')*np.ones(3),(1-sst(1,4,Hh))*.6)
    elif kind=='arid':
        band=np.sin(Hh/16+1.4*f2+.35*f3)*.5+.5; C=mix(hx('#7d6b55')*np.ones(Hh.shape+(3,)),hx('#b59d7c'),band*.7+.15*f3+.1); C=mix(C,hx('#c5b08d')*np.ones(3),(1-sst(.3,.75,Sl))*.8); C=mix(C,hx('#5b4c3c')*np.ones(3),sst(2.6,4.4,Fl)*.35)
    elif kind=='dunes': C=mix(hx('#cdb68c')*np.ones(Hh.shape+(3,)),hx('#e2d2ad'),np.clip(.5+.4*f2+.2*f3,0,1)); C=mix(C,hx('#5a6236')*np.ones(3),sst(.75,1.5,f1+.8*f2)*(1-sst(5,12,Hh))*sst(.8,2,Hh)*.8); C=mix(C,hx('#a88f6a')*np.ones(3),sst(.3,.8,Sl))
    else: C=mix(hx('#b9ae98')*np.ones(Hh.shape+(3,)),hx('#8f938a'),np.clip(.5+.5*f2,0,1)); C=mix(C,hx('#4f5e3a')*np.ones(3),sst(.6,1.2,f2+.3*f1)*.7)
    lin=lambda c:np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); enc=lambda c:np.where(c>.0031308,1.055*np.maximum(c,1e-9)**(1/2.4)-.055,12.92*c); C=enc(lin(np.clip(C,0,1))*np.clip(Ao,0,1.05)[...,None]**1.1)
    # houses: on ground flat enough to build on
    if kind in('cliffs','white','harbour','fjordwide','fjord','dunes'):
        want={'cliffs':900,'white':1000,'harbour':1500,'fjordwide':190,'fjord':34,'dunes':26}[kind]; tries=0
        cen={'cliffs':[1500,4600,7600],'white':[1300,3600,6400,8100],'harbour':[1200,3400,5600,7800],'fjordwide':[1500,5200],'fjord':[2100],'dunes':[4300]}[kind]
        while len(town)<want and tries<400000:
            tries+=1; c=cen[rng.integers(len(cen))]; sp={'cliffs':620,'white':760,'harbour':1000,'fjordwide':640,'fjord':190,'dunes':300}[kind]; x=(c+rng.normal(0,sp*.55))%LX; z=rng.uniform(4,900 if kind!='fjord' else 260); i=int(x/dx)%NX;j=int(z/dz); y=h[j,i]; sl=slope[j,i]
            lim={'white':1.05,'cliffs':.72,'harbour':.5}.get(kind,.42)
            if y<{'white':150,'fjord':2.2,'fjordwide':2.2,'dunes':2.0}.get(kind,2.6) or y>{'white':330,'cliffs':330,'harbour':120,'fjord':40,'fjordwide':46,'dunes':9}[kind] or sl>lim: continue
            if rng.random()>math.exp(-((abs((x-c+LX/2)%LX-LX/2))/sp)**2*1.4)*math.exp(-z/ (520 if kind!='white' else 420)): continue
            w,d=rng.uniform(7,15),rng.uniform(7,13); st=rng.choice([1,2,2,3,3,4]) if kind in('cliffs','harbour') else rng.choice([1,2,2]); hh=st*3.1+rng.uniform(0,1); a=math.atan2(gx[j,i],gz[j,i]) if sl>.08 else rng.uniform(-.2,.2); town.append([round(x-LX/2,1),round(float(y-min(3.5,sl*7)),1),round(z,1),round(w,1),round(hh+min(3.5,sl*7),1),round(d,1),round(a+rng.choice([0,0,math.pi/2]),2),int(rng.integers(0,6))])
    lo,hi=float(h.min()),float(h.max()); q=((h-lo)/(hi-lo)*65535).astype('<u2'); step=2 if kind in('skyline','dunes') else 1
    q[::step, ::step].tofile(f'{out}/coast-{kind}.bin'); Image.fromarray((np.clip(C,0,1)*255+.5).astype(np.uint8)[::-1]).save(f'{out}/coast-{kind}.webp',quality=82,method=6)
    json.dump(dict(nx=NX//step,nz=NZ//step,lx=LX,lz=LZ,lo=round(lo,2),hi=round(hi,2),town=town),open(f'{out}/coast-{kind}.json','w'),separators=(',',':'))
    L=unit=np.array([.5,.62,.6]); nn=np.stack([-gx,np.ones_like(h),-gz],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True); sh=np.clip((nn@(L/np.linalg.norm(L))),0,1)
    Image.fromarray((np.clip(C[::2, ::2]*(.25+.95*sh[...,None]),0,1)*255).astype(np.uint8)[::-1]).save(f'/tmp/co-{kind}.jpg'); print(kind,'top',round(hi),'m, houses',len(town),os.path.getsize(f'{out}/coast-{kind}.webp')//1024,'KB',flush=True)
for k in sys.argv[1:] or ['fjord','fjordwide','cliffs','white','harbour','arid','dunes','islets','skyline']: build(k)
