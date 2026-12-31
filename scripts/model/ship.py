"""MS Sabine, outside."""
import sys, os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *; from hull import *; from mats import M as MATS
import bake
OUT=os.path.join(os.path.dirname(__file__),'../../public/m')
k=Kit(density=9,seed=4); L=k.extra.setdefault('lights',[])
rng=np.random.default_rng(3)
y4,y5,y6,y7,y8,y9,y10,y11=[D[n]['y'] for n in range(4,12)]

def rail(path,y,node=None,h=1.1,close=False,glass=False,mat='steel',step=1.5,wires=3,top='steel',lm=.4):
    """open rail along x,z points"""
    A=np.asarray(path,float); A=np.concatenate([A,A[:1]]) if close else A
    seg=np.linalg.norm(np.diff(A,axis=0),axis=1); c=np.concatenate([[0],np.cumsum(seg)]); n=max(1,int(c[-1]/step)); t=np.linspace(0,c[-1],n+1)
    X=np.interp(t,c,A[:,0]);Z=np.interp(t,c,A[:,1])
    with k.on(node,lm):
        P3=lambda h: np.stack([A[:,0],np.full(len(A),y+h),A[:,1]],-1)
        k.sweep([(-.035,-.02),(.035,-.02),(.035,.02),(-.035,.02)],P3(h),top)
        if glass:
            for a,b in zip(A[:-1],A[1:]):
                k.quad((a[0],y+.06,a[1]),(b[0],y+.06,b[1]),(b[0],y+h-.03,b[1]),(a[0],y+h-.03,a[1]),'glass'); k.quad((b[0],y+.06,b[1]),(a[0],y+.06,a[1]),(a[0],y+h-.03,a[1]),(b[0],y+h-.03,b[1]),'glass')
        else:
            for w in range(1,wires+1): k.sweep([(-.01,-.01),(.01,-.01),(.01,.01),(-.01,.01)],P3(h*w/(wires+1)),mat,cap=False)
        for x,z in zip(X,Z): k.box(.04,h,.04,mat,x,y,z,skip='-y+y')

# ================================================================= hull
def X_of(s): return np.interp(s,[0,.10,.22,.60,.80,1],[-101.6,-92,XA,XF,88,110])
S=np.concatenate([np.linspace(0,.10,22)[:-1]**1.0,np.linspace(.10,.22,16)[:-1],np.linspace(.22,.60,40)[:-1],np.linspace(.60,1,64)])
X0=X_of(S); wb=np.clip((X0-XF)/(110-XF),0,1)**1.4; wa=np.clip((XA-X0)/(101.6+XA),0,1)**1.4
def hull_pt(i,y):
    x=X0[i]+wb[i]*(stem(y)-110)+wa[i]*(stern(y)+101.6); return x
def strip(rows,mat,lm=1,off=0.0,i0=0,i1=None):
    """rows: functions of x giving y"""
    i1=len(S) if i1 is None else i1; idx=np.arange(i0,i1); G=np.zeros((len(idx),len(rows),3))
    for j,f in enumerate(rows):
        y=np.array([float(f(X0[i])) if callable(f) else float(f) for i in idx]); x=np.array([float(hull_pt(i,yy)) for i,yy in zip(idx,y)]); G[:,j]=np.stack([x,y,hb(x,y)+off],-1)
    d=np.gradient(G,axis=0);e=np.gradient(G,axis=1);N=unit(np.cross(e,d)); N=np.where((N[...,2:]<0),-N,N)
    N[-1]=N[-2]
    uv=G[...,[0,1]]
    k.grid(G,mat,lm,N=N,uvs=uv,flip=False) if False else k.grid(G[::-1],mat,lm,N=N[::-1],uvs=uv[::-1])
    G2=G*V(1,1,-1);N2=N*V(1,1,-1); k.grid(G2,mat,lm,N=N2,uvs=uv)
with k.on('hull'):
    strip([-7,-6.2,-5.2,-4.2,-2.6,-1.2,0,.9],'boot',.4)
    strip([.9,1.18],'stripe',.6)
    st=lambda f:(lambda x: ytop(x)-f)
    strip([1.18,2.2,3.3,4.5,5.7,6.5,7.0,st(1.02)],'hull')
    strip([st(1.02),st(.78)],'stripe'); strip([st(.78),st(.4),st(0)],'hull')
    # inside of the bulwark and its teak cap
    G=[]
    for sg in (-1,1):
        x=np.linspace(-100.8,108.6,120); yt=ytop(x); w=hb(x,yt)
        yb=np.where(x>XF+6,10.4,np.where(x<XA-3,y6,y5)); yb=np.minimum(yb,yt-.02)
        A=np.stack([np.stack([x,yb,sg*(np.minimum(hb(x,yb),w)-.16)],-1),np.stack([x,yt,sg*(w-.16)],-1)],1); N=np.zeros_like(A);N[...,2]=-sg
        k.grid(A if sg<0 else A[::-1],'white',.6,N=N if sg<0 else N[::-1])
        k.sweep([(-.16,-.03),(.16,-.03),(.16,.05),(-.16,.05)],np.stack([x,yt+.03,sg*(w-.09)],-1),'teak',.5)
    # transom: two decks of glass that look back over the wake
    def tz(y): return float(hb(stern(y)+3.4,y))-3.4
    ys=[-7,-5,-3,-1,.9,1.18,4.4]; 
    for a,b,m in [(-7,.9,'boot'),(.9,1.18,'stripe'),(1.18,4.4,'hull')]:
        yy=np.linspace(a,b,5); zz=np.linspace(-1,1,9); G=np.array([[[float(stern(y)),y,q*tz(y)] for y in yy] for q in zz]); k.grid(G,m,.7)
    for a,b,m in [(10.75,11.2,'hull')]:
        G=np.array([[[float(stern(y)),y,q*tz(y)] for y in (a,b)] for q in np.linspace(-1,1,9)]); k.grid(G,m)
    n=7
    for i in range(n+1):
        q=-1+2*i/n; k.rod((float(stern(4.4)),4.4,q*tz(4.4)),(float(stern(10.75)),10.75,q*tz(10.75)),.11,'white',6)
    for y in (4.4,7.55,10.75): k.rod((float(stern(y)),y,-tz(y)),(float(stern(y)),y,tz(y)),.10,'white',6)
    G=np.array([[[float(stern(y))+.06,y,q*tz(y)] for y in (4.4,7.5,10.75)] for q in np.linspace(-1,1,n+1)]); k.grid(G,'win',.1)
    # windows
    def onhull(x,y,w,h,mat='win',frame='white',off=.03,f=.09,lm=.3,round=False):
        for sg in (-1,1):
            z=float(hb(x,y)); zx=float(hb(x+w/2,y)-hb(x-w/2,y))/w; zy=float(hb(x,y+h/2)-hb(x,y-h/2))/h
            a=V(1,0,zx);b=V(0,1,zy); a/=np.linalg.norm(a);b/=np.linalg.norm(b);nrm=np.cross(a,b); c=V(x,y,z)+nrm*off
            m=np.eye(4);m[:3,0]=a;m[:3,1]=b;m[:3,2]=nrm;m[:3,3]=c
            if sg<0: m=np.diag([1,1,-1,1.])@m
            with k.at(m=m):
                if round:
                    t=np.linspace(0,TAU,17); k.sweep([(-f/2,-.03),(f/2,-.03),(f/2,.03),(-f/2,.03)],np.stack([np.cos(t[:-1])*w/2,np.sin(t[:-1])*w/2,0*t[:-1]],-1),frame,lm,close=True,up=(0,0,1))
                    with k.at(m=rx(math.pi/2)): k.disc(w/2,mat,y=.0,seg=16,lm=.1)
                else:
                    X,Y=w/2,h/2; k.quad((-X,-Y,0),(X,-Y,0),(X,Y,0),(-X,Y,0),mat,.1)
                    for (cx,cy,ww,hh) in ((0,Y+f/2,w+2*f,f),(0,-Y-f/2,w+2*f,f),(X+f/2,0,f,h),(-X-f/2,0,f,h)):
                        with k.at(cx,cy-hh/2,0): k.box(ww,hh,.07,frame,skip='-z',lm=lm)
    for x in np.arange(-58,72,3.7): onhull(x,2.75,.62,.62,'win','steel',.02,.07,round=True)
    for x in np.arange(-60.5,20,3.7): onhull(x,5.75,2.5,1.45)
    for x in np.arange(-94.85,-67,3.35): onhull(x,7.55,2.75,5.5,f=.12)
    # shell doors, mooring ports
    for x,w,h,y in ((62,3.4,3,2.9),(-64.4,1.4,2.6,2.7),(21.5,2.6,3,2.9)):
        for sg in (-1,1):
            z=float(hb(x,y))+.012
            for a,b in (((x-w/2,y-h/2),(x+w/2,y-h/2)),((x-w/2,y+h/2),(x+w/2,y+h/2)),((x-w/2,y-h/2),(x-w/2,y+h/2)),((x+w/2,y-h/2),(x+w/2,y+h/2))): k.rod((a[0],a[1],sg*z),(b[0],b[1],sg*z),.022,'dark',4,.1)
    for x in (84,89,-96.5): onhull(x,8.6 if x>0 else 3.0,1.1,.6,'dark','steel',.03,.08)
    # anchors
    for sg in (-1,1):
        x,y=93.0,6.6; z=float(hb(x,y)); zx=float(hb(x+1,y)-hb(x-1,y))/2; zy=float(hb(x,y+1)-hb(x,y-1))/2; a=unit(V(1,0,zx)[None])[0]; nr=unit(np.cross(a,V(0,1,zy))[None])[0]; b=np.cross(nr,a); m=np.eye(4);m[:3,0]=a;m[:3,1]=b;m[:3,2]=nr;m[:3,3]=V(x,y,z)
        if sg<0: m=np.diag([1,1,-1,1.])@m
        with k.at(m=m):
            k.disc(.01,'dark'); 
            with k.at(m=rx(math.pi/2)): k.disc(.95,'dark',y=.03,seg=20,lm=.3); k.lathe([(.95,0),(1.08,.0),(1.08,.12),(.95,.12)],'hull',seg=20,sharp=(1,2),lm=.3)
            k.box(.26,1.7,.2,'steel',0,-.6,.18,b=.04,lm=.3); k.box(1.5,.34,.26,'steel',0,-1.0,.18,b=.06,lm=.3)
            for q in (-1,1): k.box(.22,.95,.2,'steel',q*.66,-.95,.2,b=.05,lm=.3)
    # ship's name and wing mark, following the plating
    def decal(x0,x1,y0,y1,mat,off=.035):
        nx=24; xs=np.linspace(x0,x1,nx+1); yy=np.linspace(y0,y1,5)
        for sg in (-1,1):
            G=np.array([[[x,y,sg*(float(hb(x,y))+off)] for y in yy] for x in xs]); U=np.array([[[(x-x0)/(x1-x0) if sg>0 else 1-(x-x0)/(x1-x0),(y-y0)/(y1-y0)] for y in yy] for x in xs])
            N=np.zeros_like(G)
            for i,x in enumerate(xs):
                for j,y in enumerate(yy): zx=float(hb(x+.5,y)-hb(x-.5,y));zy=float(hb(x,y+.5)-hb(x,y-.5)); N[i,j]=unit(V(-zx,-zy,1)[None])[0]*V(1,1,sg)
            if sg>0: k.grid(G,mat,.02,N=N,uvs=U)
            else: k.grid(G[::-1],mat,.02,N=N[::-1],uvs=U[::-1])
    decal(69,86,6.5,8.9,'name')
    zz=np.linspace(-6.4,6.4,3); x=float(stern(2.9))-.05; G=np.array([[[float(stern(y))-.05,y,z] for y in (1.75,3.9)] for z in zz]); U=np.array([[[(z+6.4)/12.8,v] for v in (0,1)] for z in zz]); k.grid(G,'name2',.02,uvs=U)
MATS['name2']=dict(c=MATS['name']['c'],nobake=1)
# foredeck
with k.on('hull'):
    x=np.linspace(66,108.2,40); w=hb(x,10.4)-.17; k.poly(np.concatenate([np.stack([x,-w],-1),np.stack([x,w],-1)[::-1]]),'foredeck',10.4,lm=.8)
    for sg in (-1,1):
        with k.at(88,10.4,sg*3.6):
            k.box(2.2,.35,1.5,'grey',b=.05); k.cyl(.62,1.5,'white',0,1.0,-.75,m=rx(math.pi/2),seg=16) if False else None
            with k.at(0,1.0,-.8,m=rx(math.pi/2)): k.cyl(.55,1.6,'white',seg=16); k.cyl(.7,.12,'dark',seg=16); k.cyl(.7,.12,'dark',0,1.5,0,seg=16)
            k.box(1.0,.9,.8,'white',-1.3,.3,0,b=.08)
        for x in (80,84,94,98.5):
            for q in (-.35,.35): k.cyl(.2,.62,'dark',x+q,10.4,sg*(float(hb(x,10.4))-1.7),seg=12,b=.05,lm=.4)
            k.box(1.3,.1,.55,'dark',x,10.4,sg*(float(hb(x,10.4))-1.7),lm=.4)
        k.sweep([(-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05)],[(98,11.15,sg*3.6),(93.5,10.75,sg*4.4),(90,10.9,sg*3.8)],'dark',.2)
    # breakwater
    for sg in (-1,1): k.sweep([(-.05,0),(.05,0),(.05,1.15),(-.05,1.15)],[(83,10.4,0),(78,10.4,sg*9.4)],'white',.6)
    k.cyl(.17,7.5,'white',103,10.4,0,r1=.09,seg=10); k.rod((103,16.4,-1.0),(103,16.4,1.0),.05,'white'); k.cyl(.12,.3,'lamp',103,17.2,0,seg=8,lm=.2)
    for x,z in ((76,5),(76,-5),(96,0)): k.cyl(.35,.9,'white',x,10.4,z,seg=14,b=.08); k.cyl(.55,.22,'white',x,11.2,z,seg=14,b=.06)
    # slabs inside the hull: deck 4 floor lies in the deck model; the promenade deck is node d5
# ================================================================= deck 5: promenade
def outline_mix(y,xs,ws): return np.concatenate([np.stack([xs,-ws],-1),np.stack([xs,ws],-1)[::-1]])
with k.on('d5'):
    x=np.linspace(XA-3,XF+12,60); w=hb(x,y5)-.18; k.slab(outline_mix(y5,x,w),y5-.28,y5,'teak','white','white',lm=.8)
    # deckhouse with tall windows
    F=side(5,18,y5,12.0,58,XA-1.5,71.5); F1=side(5,18,y6,12.0,58,XA-1.5,70.5)
    top=y6-.3
    for A in (F,):
        k.wall(A,y5,y5+.45,'white',False,smooth=.5); k.wall(A,y5+2.75,top,'white',False,smooth=.5)
    for sg in (-1,1):
        n=int((58-XA)/2.4)
        for i in range(n+1):
            x=XA-1.5+i*(58-XA+1.5)/n; k.box(.34,2.3,.16,'white',x,y5+.45,sg*12.0,b=.02,lm=.5)
        a,b=(XA-1.5,58); z=sg*(12.0-.07); q=[(a,y5+.45,z),(b,y5+.45,z),(b,y5+2.75,z),(a,y5+2.75,z)]; q=q if sg>0 else [q[1],q[0],q[3],q[2]]; k.quad(*q,'win',.1)
    A=F[(F[:,0]>=58-1e-6)]; k.wall(A,y5+.45,y5+2.75,'white',False,smooth=.5)
    # deck chairs along the promenade
    for sg in (-1,1):
        for x in np.arange(-52,56,6.75):
            with k.at(float(x),y5,sg*12.75,(0 if sg>0 else math.pi)):
                for q in (-.42,.42):
                    k.box(.62,.05,1.15,'teak',q,.32,.25,b=.01,lm=.5)
                    with k.at(q,.34,-.3,m=rx(-.95)): k.box(.62,.05,.8,'teak',0,0,-.38,b=.01,lm=.5)
                    for a in (-.27,.27): k.box(.04,.33,.04,'teak',q+a,0,.7,lm=.2);k.box(.04,.33,.04,'teak',q+a,0,-.2,lm=.2)
    # lifebuoys
    for sg in (-1,1):
        for x in np.arange(-48,52,18):
            t=np.linspace(0,TAU,17)[:-1]; k.tube(np.stack([x+.3*np.cos(t),y5+1.5+.3*np.sin(t),np.full(16,sg*12.14)],-1),.065,'orange',6,close=True)
    for sg in (-1,1):
        for x in np.arange(-58,58,4.5): L.append(dict(p=(float(x),top-.08,sg*13.4),w=26,s=(.25,.25)))
# ================================================================= deck 6: boats, sea-view cabins, stern terrace
SL=.28
def deck_slab(d,z,aft=None,mat='white',lm=.6,holes=(),y=None,front=None,x0=57,top=None):
    yy=D[d]['y'] if y is None else y; k.slab(side(d,20,yy-SL*.5,z,x0,aft,front),yy-SL,yy,top or mat,'white','white',holes,lm)
def front_house(d,z,y0,y1,x0=57,back=True,windows=None,rake=True,mat='white'):
    """curved, raked front of one deck. windows: (from,to) heights as fractions; band of glass set in with mullions"""
    A=side(d,26,y0,z,x0); Bp=side(d,26,y1,z,x0); keep=(A[:,0]>=x0-1e-6); A=A[keep];Bp=Bp[keep]
    lev=[0]+([windows[0],windows[1]] if windows else [])+[1]
    P=lambda v:np.stack([lerp(A[:,0],Bp[:,0],v),np.full(len(A),lerp(y0,y1,v)),lerp(A[:,1],Bp[:,1],v)],-1)
    for i,(a,b) in enumerate(zip(lev[:-1],lev[1:])):
        gl=windows and i==1; G=np.stack([P(a),P(b)],1)
        if gl: 
            c=G.mean(0); G=G.copy(); n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); n=unit(n); sgn=np.sign((n*V(1,0,0)).sum(-1).mean()) or 1; G=G-n*sgn*.10
        N=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); 
        if N[len(N)//2,0,0]<0: k.grid(G[::-1],'win' if gl else mat,.1 if gl else 1)
        else: k.grid(G,'win' if gl else mat,.1 if gl else 1)
    if windows:
        seg=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]); n=int(seg[-1]/1.9)
        for t in np.linspace(0,seg[-1],n+1):
            f=lambda v:V(np.interp(t,seg,P(v)[:,0]),lerp(y0,y1,v),np.interp(t,seg,P(v)[:,2])); k.rod(f(windows[0]),f(windows[1]),.06,mat,5,.3)
with k.on('d6'):
    # full-width aft part, narrow part behind the boats, full-width front
    x=np.linspace(-101,-76.0,24); w=hb(x,y6)-.05; k.slab(outline_mix(y6,x,w),y6-SL,y6,'teak','white','white',lm=.8)
    k.slab([(-76,-12.7),(57,-12.7),(57,12.7),(-76,12.7)],y6-SL,y6,'white','white','white',lm=.5)
    k.slab(np.concatenate([[(57.0,-15.0)],side(6,20,y6,15)[1:-1],[(57.0,15.0)]]),y6-SL,y6,'white','white','white',lm=.5)
    front_house(6,15,y6,y7-SL,windows=(.32,.72))
    for sg in (-1,1): # returns where the front house steps out over the boats
        q=[(57,y6,sg*12.4),(57,y6,sg*15),(57,y7-SL,sg*15),(57,y7-SL,sg*12.4)]; q=q if sg<0 else [q[1],q[0],q[3],q[2]]; k.quad(*q,'white')
    # aft wall and doors to the stern terrace
    k.quad((-79.5,y6,-12.4),(-79.5,y6,12.4),(-79.5,y6+.3,12.4),(-79.5,y6+.3,-12.4),'white'); k.quad((-79.5,y7-.6,-12.4),(-79.5,y7-.6,12.4),(-79.5,y7-SL,12.4),(-79.5,y7-SL,-12.4),'white'); k.quad((-79.42,y6+.3,-12.4),(-79.42,y6+.3,12.4),(-79.42,y7-.6,12.4),(-79.42,y7-.6,-12.4),'win',.1)
    for z in np.linspace(-12.4,12.4,11): k.box(.14,2.05,.14,'white',-79.5,y6+.3,z,lm=.3)
    for sg in (-1,1): q=[(-79.5,y6,sg*12.4),(-76.2,y6,sg*12.4),(-76.2,y7-SL,sg*12.4),(-79.5,y7-SL,sg*12.4)]; k.quad(*(q if sg>0 else [q[1],q[0],q[3],q[2]]),'white')
    # stern terrace: a pool that ends in glass over the wake
    X0_,X1_,Z_=-99.6,-92.4,6.2
    k.box(X1_-X0_+1.6,.62,2*Z_+1.6,'white',(X0_+X1_)/2,y6,0,b=.05,skip='+y-y'); k.slab([(X0_-.8,-Z_-.8),(X1_+.8,-Z_-.8),(X1_+.8,Z_+.8),(X0_-.8,Z_+.8)],y6+.55,y6+.64,'teak','white','white',[[(X0_,-Z_),(X1_,-Z_),(X1_,Z_),(X0_,Z_)]]); k.quad((X0_,y6+.56,Z_),(X1_,y6+.56,Z_),(X1_,y6+.56,-Z_),(X0_,y6+.56,-Z_),'poolwater',.1)
    k.quad((X0_-.02,y6+.6,Z_),(X0_-.02,y6+.6,-Z_),(X0_-.02,y6+1.15,-Z_),(X0_-.02,y6+1.15,Z_),'glass'); k.quad((X0_-.02,y6+.6,-Z_),(X0_-.02,y6+.6,Z_),(X0_-.02,y6+1.15,Z_),(X0_-.02,y6+1.15,-Z_),'glass')
    k.box(.5,.32,2.4,'teak',X1_+1.05,y6,0,b=.02); k.box(3.2,1.1,1.0,'teak',-82.2,y6,0,b=.04); k.box(3.5,.06,1.2,'white',-82.2,y6+1.1,0,b=.02)
    with k.at(-101,y6,0,m=rz(.5)): k.cyl(.07,4.4,'white',seg=8,r1=.045)
    for x in (-83,-88,-93,-98): 
        for sg in (-1,1): L.append(dict(p=(x,y7-.4 if x>-84 else y6+2.6,sg*5.5),w=30,s=(.3,.3)))
MATS['poolwater']=dict(c=(.02,.10,.10),nobake=1)
# ================================================================= decks 7, 8, 9
for d,z in ((7,15.05),(8,15.05),(9,15.05)):
    yy=D[d]['y']; yn=D[d+1]['y']
    with k.on(f'd{d}'):
        a=AFT[d]; ab=AFT[d-1]
        deck_slab(d,z,ab-.0 if d>7 else -80.4,'white',.5)
        k.slab([(ab-.0 if d>7 else -80.4,-z),(a,-z),(a,z),(ab-.0 if d>7 else -80.4,z)],yy-.0,yy+.012,'teak','white','white',lm=.5) if d>7 else None
        front_house(d,15,yy,yn-SL,windows={7:(.32,.74),8:(.26,.88),9:(.12,.86)}[d])
        # aft face
        for q0,q1,m,o in ((0,.12,'white',0),(.12,.86,'win',.08),(.86,1,'white',0)):
            h=yn-SL-yy; k.quad((a+o,yy+h*q0,-13.2),(a+o,yy+h*q0,13.2),(a+o,yy+h*q1,13.2),(a+o,yy+h*q1,-13.2),m,.1 if m=='win' else 1)
        for zz in np.linspace(-13.2,13.2,13): k.box(.14,(yn-SL-yy)*.74,.12,'white',a,yy+(yn-SL-yy)*.12,zz,lm=.3)
        for sg in (-1,1): q=[(a,yy,sg*13.2),(-76.2,yy,sg*13.2),(-76.2,yn-SL,sg*13.2),(a,yn-SL,sg*13.2)]; k.quad(*(q if sg>0 else [q[1],q[0],q[3],q[2]]),'white')
        for zz in np.arange(-11,12,5.5): L.append(dict(p=(a-1.0,yn-SL-.1,float(zz)),w=14,s=(.2,.2)))
with k.on('d8'): # bridge wings
    for sg in (-1,1):
        w=[(58.5,sg*14.6),(63.2,sg*14.6),(62.6,sg*17.9),(59.3,sg*17.9)]; w=w if sg>0 else w
        k.slab(w,y8-SL,y8+.95,'white','white','white',lm=.7); k.slab([(p[0],p[1]) for p in w],y9-SL-.42,y9-SL+.05,'white','white','white',lm=.7)
        A=np.array(w); c=A.mean(0); A2=c+(A-c)*.965; ar=np.sum(A2[:,0]*np.roll(A2[:,1],-1)-np.roll(A2[:,0],-1)*A2[:,1]); k.wall(A2,y8+.95,y9-SL-.42,'win',True,.1,out=ar>0)
        for p in w: k.rod((p[0],y8+.9,p[1]),(p[0],y9-SL-.4,p[1]),.07,'white',5,.3)
        k.cyl(.1,.1,'lamp',61,y9+.02,sg*17.6,seg=8,lm=.1)
# ================================================================= deck 10: lido
VX=PLAN['voidLido']['x'];VZ=PLAN['voidLido']['z']
with k.on('d10'):
    deck_slab(10,15.05,AFT[10],'teak',.9)
    # spa: curved glass front looking over the bow
    front_house(10,14.2,y10,y11-SL,x0=57,windows=(.06,.90))
    for sg in (-1,1):
        for a,b in ((33,57),):
            z=sg*14.2
            for q0,q1,m,o in ((0,.10,'white',0),(.10,.88,'win',.07),(.88,1,'white',0)):
                h=y11-SL-y10; q=[(a,y10+h*q0,z-sg*o),(b,y10+h*q0,z-sg*o),(b,y10+h*q1,z-sg*o),(a,y10+h*q1,z-sg*o)]; k.quad(*(q if sg>0 else [q[1],q[0],q[3],q[2]]),m,.1 if m=='win' else 1)
            for x in np.linspace(a,b,14): k.box(.13,(y11-SL-y10)*.8,.12,'white',x,y10+.3,z,lm=.3)
    for sx,a in ((1,33.0),(-1,20.0)):
        pass
    k.quad((33,y10,-14.2),(33,y10,14.2),(33,y11-SL,14.2),(33,y11-SL,-14.2),'white',.7)
    # pavilion between pool and spa (closed on the plan): lift lobby and bar back
    for z0,z1 in ((-9,9),):
        k.wall([(20,z0),(31,z0),(31,z1),(20,z1)],y10,y11-SL,'white',True,.7); k.quad((19.95,y10+.1,-7.5),(19.95,y10+.1,7.5),(19.95,y10+2.7,7.5),(19.95,y10+2.7,-7.5),'win',.1)
        for z in np.linspace(-7.5,7.5,7): k.box(.1,2.6,.12,'white',19.95,y10+.1,z,lm=.3)
    # aft pavilion: cafe
    k.wall([(-66,-10.5),(-38,-10.5),(-38,10.5),(-66,10.5)],y10,y11-SL,'white',True,.8)
    for sg in (-1,1):
        q=[(-65,y10+.25,sg*10.55),(-39,y10+.25,sg*10.55),(-39,y10+2.75,sg*10.55),(-65,y10+2.75,sg*10.55)]; k.quad(*(q if sg>0 else [q[1],q[0],q[3],q[2]]),'win',.1)
        for x in np.linspace(-65,-39,12): k.box(.12,2.5,.1,'white',x,y10+.25,sg*10.58,lm=.3)
    k.quad((-66.05,y10+.1,-9),(-66.05,y10+.1,9),(-66.05,y10+2.8,9),(-66.05,y10+2.8,-9),'win',.1)
    for z in np.linspace(-9,9,8): k.box(.1,2.7,.12,'white',-66.05,y10+.1,z,lm=.3)
    k.quad((-37.94,y10+.1,9),(-37.94,y10+.1,-9),(-37.94,y10+2.8,-9),(-37.94,y10+2.8,9),'win',.1)
    for z in np.linspace(-9,9,8): k.box(.1,2.7,.12,'white',-37.95,y10+.1,z,lm=.3)
    # glass screens along the sides, rails aft
    for sg in (-1,1):
        for x in np.arange(-38,33,2.2):
            a,b=x+.05,x+2.15; z=sg*14.75
            k.quad((a,y10+.12,z),(b,y10+.12,z),(b,y10+1.95,z),(a,y10+1.95,z),'glass',.1);k.quad((b,y10+.12,z),(a,y10+.12,z),(a,y10+1.95,z),(b,y10+1.95,z),'glass',.1)
            k.box(.07,2.05,.09,'white',x,y10,z,lm=.4)
        k.sweep([(-.05,-.03),(.05,-.03),(.05,.03),(-.05,.03)],[(-38,y10+2.03,sg*14.75),(33,y10+2.03,sg*14.75)],'white',.5)
    rail([(-38,-14.75),(-73.7,-14.75),(-73.7,14.75),(-38,14.75)],y10,glass=True)
    for x in np.arange(-34,20,6.0):
        for sg in (-1,1): L.append(dict(p=(float(x),y11-.4,sg*11.5),w=36,s=(.4,.2)))
    for z in (-9,0,9): L.append(dict(p=(-69.5,y10+3,z),w=30,s=(.3,.3)))
with k.on('d10pool'): # simple stand-in for the pool; the full pool deck is its own model
    px0,px1,pz=-22.0,3.0,4.3; r=1.6; t=np.linspace(0,math.pi/2,6); rr=lambda g:[(cx+(r+g)*math.cos(a0+a),cz+(r+g)*math.sin(a0+a)) for cx,cz,a0 in ((px0+r,-pz+r,math.pi),(px1-r,-pz+r,1.5*math.pi),(px1-r,pz-r,0),(px0+r,pz-r,.5*math.pi)) for a in t]
    k.slab(rr(1.1),y10,y10+.42,'white','white','white',[rr(0)],.8); k.poly(rr(.02),'poolwater',y10+.34,lm=.1); k.slab(rr(1.15),y10+.42,y10+.46,'teak','teak','teak',[rr(-.02)],.6)
    for z in (-2.6,2.6): k.lathe([(2.3,0),(2.3,.5),(2.2,.56),(1.55,.56),(1.55,.3)],'white',8.6,y10,z,seg=30,sharp=(1,3)); k.disc(1.55,'poolwater',8.6,y10+.48,z,30,.1)
# ================================================================= deck 11: gallery round the pool, lounge, funnel
with k.on('d11'):
    hole=[(VX[0],-VZ),(VX[1],-VZ),(VX[1],VZ),(VX[0],VZ)]
    # rounded opening
    r=3.0; t=np.linspace(0,math.pi/2,7); cs=[(VX[0]+r,-VZ+r,math.pi),(VX[1]-r,-VZ+r,1.5*math.pi),(VX[1]-r,VZ-r,0),(VX[0]+r,VZ-r,.5*math.pi)]
    hole=[(cx+r*math.cos(a0+a),cz+r*math.sin(a0+a)) for cx,cz,a0 in cs for a in t]
    out=np.concatenate([[(-67,-13.6)],side(11,20,y11,14.2,50,-60,FRONT(y11))[1:-1],[(-67,13.6)]])
    k.slab(out,y11-SL,y11,'teak','white','white',[hole],.9)
    rail(hole,y11,close=True,glass=True)
    rail(np.concatenate([out[(out[:,0]<46)&(out[:,1]>0)],[(-66.8,13.4),(-66.8,-13.4)],out[(out[:,0]<46)&(out[:,1]<0)]]) if False else [(44,-14.0),(-66.8,-13.4),(-66.8,13.4),(44,14.0)],y11,glass=True)
    # observation lounge: a glass drum over the bow
    A=side(11,26,y11,11.6,40,30,58.6); A2=side(11,26,y11+3.2,11.0,40,30,57.0)
    def ring(v): return np.stack([lerp(A[:,0],A2[:,0],v),np.full(len(A),y11+3.2*v),lerp(A[:,1],A2[:,1],v)],-1)
    for a,b,m in ((0,.12,'white'),(.12,.9,'win'),(.9,1,'white')):
        G=np.stack([ring(a),ring(b)],1); 
        if m=='win': G=G*V(.997,1,.992)
        k.grid(G[::-1] if np.cross(G[1,0]-G[0,0],G[0,1]-G[0,0])[2]>0 else G,m,.1 if m=='win' else 1)
    seg=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))])
    for t_ in np.linspace(0,seg[-1],30):
        f=lambda v:V(np.interp(t_,seg,ring(v)[:,0]),y11+3.2*v,np.interp(t_,seg,ring(v)[:,2])); k.rod(f(.1),f(.92),.055,'white',5,.3)
    k.quad((30,y11,-11.6),(30,y11,11.6),(30,y11+3.2,11),(30,y11+3.2,-11),'white')
    # rim lamps
    for x in np.arange(-26,12,4.8):
        for sg in (-1,1): k.box(.5,.05,.12,'lamp',float(x),y11-SL-.05,sg*(VZ+.5),lm=.2)
    for x,z,r in ((-57,0,2.7),(20.5,5.4,2.0),(20.5,-5.4,2.0)):
        k.lathe([(r+.9,0),(r+.9,.5),(r+.8,.56),(r+.02,.56),(r,.5),(r,.2)],'white',x,y11,z,seg=36,sharp=(1,3)); k.disc(r,'poolwater',x,y11+.48,z,36,.1); k.lathe([(r+1.5,0),(r+1.5,.24),(r+.9,.24)],'teak',x,y11,z,seg=36,sharp=(1,))
    for x in (-64,-50):
        for z in (-9,9): L.append(dict(p=(x,y11+3.2,z),w=34,s=(.3,.3)))
    k.box(5.6,1.12,1.0,'teak',26.4,y11,0,r=math.pi/2,b=.04); k.box(6.0,.07,1.25,'white',26.4,y11+1.12,0,r=math.pi/2,b=.02)
    for z in (-2.7,2.7): k.cyl(.07,2.7,'white',26.4,y11,z,seg=8)
    k.box(3.2,.12,7.4,'white',26.6,y11+2.7,0,b=.05)
MATS['court']=dict(c=MATS['hull']['c'])
def funnel(x0,y0,H,mat='hull'):
    """raked wing-shaped funnel"""
    def ring(v,g=0):
        l=lerp(15.5,9.4,v**.8)+g; w=lerp(7.2,4.6,v)+g*.6; cx=x0-5.6*v**1.15; a=np.linspace(0,TAU,57); e=2.5
        c=np.sign(np.cos(a))*np.abs(np.cos(a))**(2/e); q=np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)
        x=cx+c*l/2; z=q*w/2*(1-.42*np.clip(-c,0,1)**1.6); return np.stack([x,np.full(57,y0+H*v),-z],-1)
    def band(vs,m,g=0,lm=1): 
        G=np.stack([ring(v,g) for v in vs],1); k.grid(G,m,lm,True)
    band(np.linspace(0,.16,3),'white'); band(np.linspace(.16,.2,2),'buff',.12); band(np.linspace(.2,.80,8),mat); band([.80,.86],'stripe',.05); band(np.linspace(.86,1,3),mat)
    G=ring(1.0); P=G[:-1]; k.poly(P[:,[0,2]],'dark',y0+H-.35,lm=.6)
    for dx,dz,r in ((1.8,.7,.5),(1.8,-.7,.5),(.2,.75,.42),(.2,-.75,.42),(-1.4,0,.55),(-2.8,0,.35)):
        with k.at(x0-5.6+dx,y0+H-.4,dz,m=rz(.28)): k.cyl(r,2.1,'dark',seg=14,cap=False); k.lathe([(r*.86,2.1),(r*.86,1.2)],'dark',seg=14); k.disc(r*.86,'dark',y=1.3,seg=14)
    # wing mark on both sides
    for sg in (-1,1):
        vs=np.linspace(.32,.74,5); xs=np.linspace(-3.0,3.3,7); C=[]
        for u in xs:
            row=[]
            for v in vs:
                R=ring(v,.06); R=R[(R[:,2]*sg)>0]; R=R[np.argsort(R[:,0])]; cx=x0-5.6*v**1.15; row.append([cx+u,y0+H*v,np.interp(cx+u,R[:,0],R[:,2])+sg*.03])
            C.append(row)
        C=np.array(C); U=np.array([[[(i/6) if sg>0 else 1-i/6,j/4] for j in range(5)] for i in range(7)])
        if sg>0: k.grid(C,'funnelmark',.02,uvs=U)
        else: k.grid(C[::-1],'funnelmark',.02,uvs=U[::-1])
with k.on('d11'):
    k.wall([(-43.5,-6.2),(-29.5,-6.2),(-29.5,6.2),(-43.5,6.2)],y11,y11+2.7,'white',True,.8); k.slab([(-46,-7.2),(-28.5,-7.2),(-27.4,-5.5),(-27.4,5.5),(-28.5,7.2),(-46,7.2)],y11+2.7,y11+2.95,'white','white','white',lm=.8)
    funnel(-36.0,y11+2.95,10.6)
    for sg in (-1,1):
        for x in (-41,-36,-31): k.box(1.4,1.2,.1,'dark',x,y11+.8,sg*6.23,lm=.3)
        for x in (-40,-34): L.append(dict(p=(x,y11+3.2,sg*6.6),w=170,s=(.5,.3),d=(0,1,-sg*.45),c=(1,.86,.66)))
# ================================================================= deck 12: roof, mast, domes
y12=y11+3.2
with k.on('d12'):
    A=side(11,26,y12,11.9,40,27.5,58.2); k.slab(A,y12,y12+.32,'white','white','white',lm=.8); y=y12+.32
    # mast
    def leg(p,q,r0,r1): k.tube([p,q],[r0,r1],'white',10)
    with k.at(41,y,0):
        k.box(4.2,1.5,3.4,'white',0,0,0,b=.3)
        P=lambda u,h,s=1: V(-1.0-u*1.9,1.5+h,0)
        G=[]
        for v in np.linspace(0,1,8):
            a=np.linspace(0,TAU,25); l,w=lerp(2.6,.7,v),lerp(1.5,.45,v); G.append(np.stack([-.4-2.6*v+np.cos(a)*l/2,np.full(25,1.4+9.2*v),-np.sin(a)*w/2],-1))
        k.grid(np.stack(G,1),'white',1,True)
        for h,wd in ((3.6,3.3),(5.8,2.5),(7.8,1.7)):
            x=-.4-2.6*h/9.2; k.box(.8,.14,2*wd,'white',x,1.4+h,0,b=.05); 
            for z in (-wd+.3,wd-.3): k.cyl(.07,.35,'white',x,1.5+h,z,seg=6,lm=.3); k.cyl(.10,.16,'lamp',x,1.85+h,z,seg=6,lm=.1)
        k.box(.22,.2,3.6,'white',.55,5.35,0,b=.05); k.box(.5,.45,.5,'white',.55,4.9,0,b=.06); k.box(.2,.18,2.6,'white',.1,7.55,0,b=.05); k.box(.4,.4,.4,'white',.1,7.15,0,b=.06)
        k.cyl(.05,2.4,'white',-3.0,10.6,0,seg=6); k.cyl(.05,3.4,'white',-2.0,8.6,.8,seg=6,r1=.02); k.cyl(.05,3.4,'white',-2.0,8.6,-.8,seg=6,r1=.02)
    for x,z,r in ((34.5,6.2,1.75),(34.5,-6.2,1.75),(48,4.4,.8),(48,-4.4,.8)):
        k.cyl(r*.55,.7,'white',x,y,z,seg=16); a=np.linspace(-.75,math.pi/2,12); k.lathe([(max(r*math.cos(q),.001),r*math.sin(q)+r*.9+.35) for q in a],'white',x,y,z,seg=28)
    for x,z in ((52,3),(52,-3),(31,0),(36,2)): k.cyl(.3,.8,'white',x,y,z,seg=12,b=.06); k.cyl(.45,.2,'white',x,y+.7,z,seg=12,b=.05)
    rail([(28,-11.5),(28,11.5)],y,step=2)
# ================================================================= repeated pieces (own models)
def bay(kit,kind):
    """one balcony or sea-view bay, module 3.7 wide, centred, facing +z. y=0 is the deck. Glass has its own node"""
    W=PLAN['module']; h=2.9-SL
    if kind=='bal':
        zb,zr=13.2,14.98
        with kit.on('par' if kit.node=='bal' else None): kit.box(.07,h,zr-zb-.02,'white',-W/2,0,(zb+zr)/2,b=.015,lm=1)   # partition, its own piece so suites can leave it out
        kit.quad((-W/2,.012,zr+.02),(W/2,.012,zr+.02),(W/2,.012,zb),(-W/2,.012,zb),'teak',1,rot=False)
        kit.quad((-W/2,h-.006,zb),(W/2,h-.006,zb),(W/2,h-.006,zr+.05),(-W/2,h-.006,zr+.05),'white',.7)
        # back wall: glass doors and a panel
        gx0,gx1=-1.5,1.35
        kit.quad((gx1,0,zb),(W/2,0,zb),(W/2,h,zb),(gx1,h,zb),'white'); kit.quad((-W/2,0,zb),(gx0,0,zb),(gx0,h,zb),(-W/2,h,zb),'white'); kit.quad((gx0,2.28,zb),(gx1,2.28,zb),(gx1,h,zb),(gx0,h,zb),'white')
        for x in (gx0,(gx0+gx1)/2,gx1): kit.box(.07,2.28,.09,'dark',x,0,zb,lm=.5)
        kit.box(gx1-gx0,.07,.09,'dark',(gx0+gx1)/2,2.22,zb,lm=.5); kit.quad((gx0,.02,zb-.03),(gx1,.02,zb-.03),(gx1,2.24,zb-.03),(gx0,2.24,zb-.03),'win',.05)
        # rail
        kit.box(W,.045,.10,'teak',0,1.10,zr,b=.01,lm=.6)
        for x in (-W/2+.05,-W/6,W/6): kit.box(.045,1.1,.05,'steel',x,0,zr,lm=.3,skip='-y+y')
        kit.box(W,.07,.05,'steel',0,.05,zr,lm=.3)
        kit.quad((-W/2,.13,zr),(W/2,.13,zr),(W/2,1.09,zr),(-W/2,1.09,zr),'glass',.05); kit.quad((W/2,.13,zr),(-W/2,.13,zr),(-W/2,1.09,zr),(W/2,1.09,zr),'glass',.05)
        # two chairs and a table
        for x,r in ((-.95,.35),(.75,-.35)):
            with kit.at(x,0,14.0,r):
                kit.box(.56,.09,.54,'canvas',0,.36,.02,b=.03,lm=.8)
                with kit.at(0,.42,-.24,m=rx(-.22)): kit.box(.56,.52,.08,'canvas',b=.03,lm=.8)
                for q in (-.3,.3): kit.box(.04,.62,.5,'teak',q,0,0,lm=.4,b=.008)
        kit.cyl(.25,.03,'teak',-.1,.46,14.15,seg=14,lm=.6); kit.cyl(.03,.46,'dark',-.1,0,14.15,seg=6,lm=.2)
        kit.box(.22,.03,.22,'lamp',0,h-.035,14.1,lm=.05)
    else:
        zb=12.4
        x0,x1,y0,y1=-1.25,1.25,.72,2.15
        for a in ((-W/2,0,W/2,y0),(-W/2,y1,W/2,h),(-W/2,y0,x0,y1),(x1,y0,W/2,y1)): kit.quad((a[0],a[1],zb),(a[2],a[1],zb),(a[2],a[3],zb),(a[0],a[3],zb),'white')
        for cx,cy,ww,hh in ((0,y0-.05,2.7,.1),(0,y1+.05,2.7,.1),(x0-.05,(y0+y1)/2,.1,y1-y0),(x1+.05,(y0+y1)/2,.1,y1-y0)): kit.box(ww,hh,.12,'white',cx,cy-hh/2,zb+.03,b=.02,lm=.5)
        kit.quad((x0,y0,zb-.05),(x1,y0,zb-.05),(x1,y1,zb-.05),(x0,y1,zb-.05),'win',.05)
def boat(kit):
    """enclosed tender: 9.6 m, white hull, buff canopy"""
    Lh=4.8; n=26; t=np.linspace(-1,1,n)
    def sec(t,prof):
        out=[]
        for f,y in prof: 
            e=(1-np.abs(t)**3.2)**.75 if False else np.clip(1-np.abs(t)**(3.4 if True else 2),0,1)**.6
            out.append((t*Lh*(1-.05*(1-f)),y+.18*t*t*(y<1.4),f*1.62*e))
        return out
    def shell(prof,mat,lm=1):
        for sg in (-1,1):
            G=np.array([[(x,y,sg*z) for x,y,z in sec(tt,prof)] for tt in t]); kit.grid(G[::-1] if sg>0 else G,mat,lm)
    shell([(.05,0),(.5,.12),(.82,.45),(.96,.9),(1,1.25)],'white'); shell([(1.0,1.25),(1.06,1.27),(1.06,1.42),(1.0,1.44)],'dark',.5); shell([(1.0,1.44),(.97,1.75),(.9,2.05),(.72,2.38),(.4,2.58),(.02,2.64)],'orange')
    for sg in (-1,1):
        for x in np.linspace(-3.2,3.0,6):
            z=1.62*float(np.clip(1-abs(x/Lh)**3.4,0,1)**.6)*.955; q=[(x-.38,1.72,sg*(z+.03)),(x+.38,1.72,sg*(z+.03)),(x+.36,2.03,sg*(z*.945+.03)),(x-.36,2.03,sg*(z*.945+.03))]; kit.quad(*(q if sg>0 else [q[1],q[0],q[3],q[2]]),'win',.05)
    kit.box(1.5,.5,1.3,'orange',-2.6,2.5,0,b=.18,lm=.6); kit.box(.05,.34,1.1,'win',-1.84,2.56,0,lm=.05)
def davit(kit):
    for x in (-3.3,3.3):
        kit.sweep([(-.13,-.16),(.13,-.16),(.13,.16),(-.13,.16)],[(x,-.1,-1.35),(x,2.2,-1.35),(x,2.75,-1.0),(x,2.86,.3)],'white',.5); kit.rod((x,2.8,.15),(x,2.1,.0),.03,'dark',5,.2); kit.box(.3,.3,.3,'dark',x,2.0,0,lm=.2)
def lounger(q):
    q.box(.68,.06,1.35,'cushion',0,.34,.32,b=.03)
    with q.at(0,.36,-.34,m=rx(.72)): q.box(.68,.06,.72,'cushion',0,0,-.34,b=.03)
    for a in (-.31,.31): q.box(.05,.06,2.0,'teak',a,.28,.0,b=.01,lm=.5)
    for a in (-.3,.3):
        for z in (-.75,.85): q.box(.05,.3,.05,'teak',a,0,z,lm=.3)
def parasol(q):
    q.cyl(.3,.07,'dark',seg=12,lm=.4); q.cyl(.025,2.35,'white',seg=6,lm=.3); n=8
    a=np.linspace(0,TAU,n+1); G=np.array([[(math.cos(t)*r,2.62-.36*(r/1.45)**1.25+(-.03 if i%2 else 0)*0,-math.sin(t)*r) for r in (0.02,.7,1.45)] for i,t in enumerate(a)]); q.grid(G,'canvas',1,True); q.grid(G[::-1]-V(0,.01,0),'canvas',.6)
def palm(q,H=4.2,seed=1,n=15):
    r=np.random.default_rng(seed); q.lathe([(.62,0),(.72,.62),(.62,.66),(.55,.55)],'white',seg=16,sharp=(1,2)); q.disc(.58,'soil',y=.52,seg=14)
    t=np.linspace(0,1,9); tx=.32*t**2; q.tube(np.stack([tx,.5+t*(H-.5),0*t],-1),.13-.05*t,'bark',8,.6); top=V(.32,H,0)
    for i in range(n):
        a=i*2.39996+r.random()*.3; up=.95-1.15*(i/n)+r.random()*.12; Ln=1.75+r.random()*.45; u=np.linspace(0,1,9); d=np.array([math.cos(a),0,math.sin(a)]); sd=np.array([-math.sin(a),0,math.cos(a)])
        c=top+d*(u*Ln*math.cos(up*.75))[:,None]+V(0,1,0)*((math.sin(up)*u-1.05*u**2.1)*Ln*.8)[:,None]; w=.30*np.sin(np.clip(u*1.02+.03,0,1)*math.pi)**.6*(1-.35*u)
        for sg in (-1,1):
            G=np.stack([c,c+sd*(sg*w)[:,None]-V(0,1,0)*(w*.55)[:,None]],1); U=np.stack([np.stack([u*Ln*3,0*u],-1),np.stack([u*Ln*3,0*u+1],-1)],1); q.grid(G,'frond',.6,uvs=U); q.grid(G[::-1],'frond',.4,uvs=U[::-1])
def cafe(q):
    q.cyl(.4,.03,'teak',0,.72,0,seg=16); q.cyl(.03,.72,'dark',seg=6,lm=.3); q.cyl(.24,.03,'dark',seg=12,lm=.3)
    for a in (0,math.pi):
        with q.at(0,0,0,a):
            with q.at(.78,0,0): q.box(.48,.07,.48,'cushion',0,.42,0,b=.03); q.box(.05,.42,.46,'rattanx',.24,.44,0,b=.02); [q.box(.04,.42,.04,'rattanx',x,0,z,lm=.3) for x in (-.2,.2) for z in (-.2,.2)]
def cabana(q):
    for x in (-1.25,1.25):
        for z in (-1.1,1.1): q.box(.09,2.35,.09,'white',x,0,z,b=.01)
    q.box(2.7,.09,2.4,'white',0,2.35,0,b=.02); q.box(2.1,.38,1.5,'cushion',0,.0,-.1,b=.08); q.box(2.1,.5,.3,'cushion',0,.36,-.8,b=.1)
    for x in (-1.18,1.18): q.curtain(.5,2.25,'canvas',x,.06,-.85,math.pi/2,folds=4,depth=.09,lm=.5,n=16)
def person(q,pose):
    """tiny figures, only ever seen from a distance: they give the ship its scale"""
    def limb(a,b,r0,r1,m): q.tube([a,V(*a)*.5+V(*b)*.5,b],[r0,(r0+r1)/2,r1],m,6)
    if pose=='stand':
        for z in (-.09,.09): limb((0,.02,z),(0,.86,z*.9),.055,.085,'cloth2')
        q.lathe([(.12,.82),(.15,1.0),(.135,1.15),(.17,1.36),(.10,1.47),(.05,1.5)],'cloth1',seg=8); 
        for z in (-.21,.21): limb((.02,1.40,z*.9),(.05,.85,z*1.15),.045,.035,'skin')
        q.lathe([(.001,1.50),(.075,1.55),(.095,1.64),(.07,1.73),(.001,1.76)],'skin',seg=8)
    else:
        q.lathe([(.12,0),(.15,.18),(.13,.32),(.165,.52),(.09,.62),(.04,.66)],'cloth1',0,.45,0,seg=8,m=rx(-.72) if pose=='lie' else np.eye(4))
        if pose=='lie':
            for x in (-.09,.09): limb((x,.45,.05),(x,.45,.92),.085,.05,'skin')
            q.lathe([(.001,0),(.09,.07),(.075,.16),(.001,.2)],'skin',0,.93,-.46,seg=8)
MATS.update(cushion=dict(c=(.72,.69,.60)),frond=dict(c=(.09,.19,.05)),bark=dict(c=(.22,.15,.09)),soil=dict(c=(.06,.045,.03)),rattanx=dict(c=(.35,.23,.13)),cloth1=dict(c=(.6,.6,.6)),cloth2=dict(c=(.3,.3,.33)),skin=dict(c=(.45,.27,.18)))
PROTO=dict(lounger=lounger,parasol=parasol,palm=palm,cafe=cafe,cabana=cabana,stand=lambda q:person(q,'stand'),lie=lambda q:person(q,'lie'))
def place():
    """where the loose things stand. rows: deck, x, y, z, turn, scale"""
    P={n:[] for n in PROTO}; r=np.random.default_rng(8); add=lambda n,d,x,y,z,t=0,sc_=1: P[n].append([d,round(float(x),2),round(float(y),2),round(float(z),2),round(float(t),3),round(float(sc_),2)])
    # gallery: two rows of sun beds each side
    for sg in (-1,1):
        for i,x in enumerate(np.arange(-26,15,1.0)):
            if i%7==6: add('parasol',11,x,y11,sg*12.3); continue
            add('lounger',11,x,y11,sg*12.5,0 if sg>0 else math.pi); 
            if r.random()<.35: add('lie',11,x,y11,sg*12.5,0 if sg>0 else math.pi)
        for i,x in enumerate(np.arange(-24,12,1.0)):
            if i%6==5: continue
            add('lounger',11,x,y11,sg*10.1,math.pi if sg>0 else 0)
            if r.random()<.3: add('lie',11,x,y11,sg*10.1,math.pi if sg>0 else 0)
        for x in (16.5,20,23.5,27): add('cabana',11,x,y11,sg*12.0,math.pi if sg>0 else 0)
        for x in (-31.0,14.6): add('palm',11,x,y11,sg*9.2,x+sg)
        for x in np.arange(-64.5,-46,1.05): add('lounger',11,x,y11,sg*11.6,0 if sg>0 else math.pi); (r.random()<.35 and add('lie',11,x,y11,sg*11.6,0 if sg>0 else math.pi))
        for x in (-63,-51): add('palm',11,x,y11,sg*6.6,sg*x)
        for x in (-59.8,-54.2): add('parasol',11,x,y11,sg*9.2)
        for x in np.arange(-90.6,-83,1.0): add('lounger',6,x,y6,sg*8.2,0 if sg>0 else math.pi); (r.random()<.4 and add('lie',6,x,y6,sg*8.2,0 if sg>0 else math.pi))
        for x in (-91.6,-82): add('palm',6,x,y6,sg*(9.6 if x>-90 else 8.6),x*sg)
        add('parasol',6,-86.8,y6,sg*6.4)
        for x in np.arange(-64,-40,3.4): add('cafe',10,x,y10,sg*12.6,.3*x)
    for z in np.arange(-12,13,3.4): add('cafe',10,-70.6,y10,z,z); (abs(z)>2 and add('parasol',10,-72.2,y10,z+1.6))
    for sg in (-1,1):
        for x in np.arange(-24,5,1.0): add('lounger',10,x,y10,sg*7.0,math.pi if sg>0 else 0); (r.random()<.35 and add('lie',10,x,y10,sg*7.0,math.pi if sg>0 else 0))
        add('palm',10,-25.6,y10,sg*5.6,sg); add('palm',10,5.4,y10,sg*5.6,2*sg)
    # walkers
    for _ in range(26): add('stand',11,r.uniform(-28,14),y11,r.choice([-1,1])*r.uniform(11.0,11.6),r.uniform(0,6.28),r.uniform(.94,1.06))
    for _ in range(12): add('stand',11,r.uniform(-65,-47),y11,r.uniform(-8,8),r.uniform(0,6.28),r.uniform(.94,1.06))
    for _ in range(9): add('stand',11,r.uniform(23,25),y11,r.uniform(-4,4),r.uniform(0,6.28),r.uniform(.94,1.06))
    for _ in range(12): add('stand',6,r.uniform(-90.5,-82),y6,r.uniform(-6,6),r.uniform(0,6.28),r.uniform(.94,1.06))
    for _ in range(34): add('stand',5,r.uniform(-56,56),y5,r.choice([-1,1])*r.uniform(13.4,14.2),r.choice([0,math.pi])+r.uniform(-.3,.3),r.uniform(.94,1.06))
    for _ in range(12): add('stand',10,r.uniform(-73,-67),y10,r.uniform(-12,12),r.uniform(0,6.28),r.uniform(.94,1.06))
    P['stand']=[p for p in P['stand'] if not (p[0]==11 and (p[1]+57)**2+p[3]**2<4.6**2)]
    return P
ALL=dict(k=k)

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
    print('ship tris',k.tris())
    if mode in('bake','export'):
        q='quick' in sys.argv; b=Kit(); 
        for d in (7,8,9):
            for m in range(PLAN['modules']):
                for sg in (0,math.pi):
                    if (d,m,sg)==(8,18,0): continue
                    with b.at(PLAN['xFwd']-(m+.5)*3.7,D[d]['y'],0,sg): bay(b,'bal')
        for m in range(PLAN['modules']):
            for sg in (0,math.pi):
                if (m,sg)==(33,0): continue
                with b.at(PLAN['xFwd']-(m+.5)*3.7,y6,0,sg): bay(b,'sea')
        for i,x in enumerate(PLAN['boats']['x']):
            for sg in (1,-1):
                if (i,sg)==(3,1): continue
                with b.at(x,PLAN['boats']['y'],sg*PLAN['boats']['z'],0 if sg>0 else math.pi): boat(b); davit(b)
        one=Kit(); at={'bal':(PLAN['xFwd']-18.5*3.7,y8,0),'sea':(PLAN['xFwd']-33.5*3.7,y6,0),'boat':(PLAN['boats']['x'][3],PLAN['boats']['y'],PLAN['boats']['z'])}; at['davit']=at['boat']; at['par']=at['bal']
        for n,f in (('bal',lambda:bay(one,'bal')),('sea',lambda:bay(one,'sea')),('boat',lambda:boat(one)),('davit',lambda:davit(one))):
            with one.on(n), one.at(*at[n]): f()
        PL=place(); spots=dict(lounger=(-12,y11,12.5),parasol=(-20,y11,12.3),palm=(-63,y11,6.6),cafe=(-70.6,y10,1.6),cabana=(20,y11,12.0),stand=(-60,y11,3.9),lie=(-14,y11,12.5))
        for n,f in PROTO.items():
            at[n]=spots[n]
            with one.on(n), one.at(*spots[n],math.pi if n=='cabana' else 0): f(one)
        # every deck is seen from outside, from above and, once the ship opens, from below; props from all round
        r=np.random.default_rng(3); X=np.linspace(-150,155,16)
        for nd in sorted({p['node'] for p in k.P}):
            ps=[p for p in k.P if p['node']==nd]; ot=[p for p in k.P if p['node']!=nd]; y0=float(np.concatenate([p['P'] for p in ps])[:,1].mean()); E=[(x,y0+h,s*z) for x in X for s in (-1,1) for h,z in ((3,45),(26,38),(2,17),(-14,30) if nd!='hull' else (9,60))]+[(x,y0+30,0) for x in X[3:-3]]
            print(nd,end=''); bake.orient(ps,E,both=False,max_eyes=200); k.P[:]=ot+ps
        for nd in sorted({p['node'] for p in one.P}):
            ps=[p for p in one.P if p['node']==nd]; ot=[p for p in one.P if p['node']!=nd]; print(nd,end=''); bake.orient(ps,bake.around(np.concatenate([p['P'] for p in ps]))); one.P[:]=ot+ps
        nb=lambda ps:[p for p in ps if not MATS[p['mat']].get('nobake')]
        lit=nb(k.P); un=[p for p in k.P if MATS[p['mat']].get('nobake')]; pl=nb(one.P); occ=[p for p in un if not p['mat'].startswith(('name','funnel'))]
        den=pack(lit,2048,14,pad=1); den2=pack(pl,1024,200,pad=2); print('texels per metre',den,den2)
        for p in un+[p for p in one.P if MATS[p['mat']].get('nobake')]: p['uv2']=np.zeros((len(p['P']),2))
        meta=dict(tris=int(k.tris()))
        # lamps inside the balcony bays and over the promenade light the neighbours too
        BL=[dict(p=(at['bal'][0],y8+2.55,14.1),w=11,s=(.2,.2)),dict(p=(at['bal'][0]-3.7,y8+2.55,14.1),w=11,s=(.2,.2)),dict(p=(at['bal'][0]+3.7,y8+2.55,14.1),w=11,s=(.2,.2))]
        MATS['lamp']['e']=1.5
        for kd in ('sky','lamps') if mode=='bake' else ():
            sp=(18 if kd=='sky' else 20)//(6 if q else 1)
            a=bake.bake_image('ship',lit,MATS,b.P+one.P+occ,2048,sp,L,kd,4); meta[kd]=bake.save_lm(f'{OUT}/ship-{kd}.webp',a,86)
            a=bake.bake_image('parts',pl,MATS,b.P+lit+occ,1024,sp*2,L+BL,kd,4); meta[kd+'P']=bake.save_lm(f'{OUT}/ship-{kd}-p.webp',a,90)
        for p in one.P:
            p['P']=p['P']-np.array(at[p['node']])
            if p['node']=='cabana': p['P']=p['P']*V(-1,1,-1);p['N']=p['N']*V(-1,1,-1)
        meta['props']=PL
        meta=dict(json.load(open(f'{OUT}/ship.json')),**meta) if mode=='export' else meta; write_glb(f'{OUT}/ship.raw.glb',merge(k.P+one.P),MATS); json.dump(meta,open(f'{OUT}/ship.json','w')); print(meta)
    if mode=='preview':
        b=Kit(); 
        for d in (7,8,9):
            for m in range(PLAN['modules']):
                for sg in (0,math.pi):
                    with b.at(PLAN['xFwd']-(m+.5)*3.7,D[d]['y'],0,sg): bay(b,'bal')
        for m in range(PLAN['modules']):
            for sg in (0,math.pi):
                with b.at(PLAN['xFwd']-(m+.5)*3.7,y6,0,sg): bay(b,'sea')
        for x in PLAN['boats']['x']:
            for sg in (1,-1):
                with b.at(x,PLAN['boats']['y'],sg*PLAN['boats']['z'],0 if sg>0 else math.pi): boat(b); davit(b)
        for n,ms in place().items():
            q=Kit(); PROTO[n](q); b.protos[n]=q.P
            for d_,x,y,z,t,s_ in ms: b.stamp(n,x,y,z,t,s_)
        P=k.P+b.P+[dict(P=V([-900,0,-900],[900,0,-900],[900,0,900],[-900,0,900]).reshape(4,3),N=np.tile(V(0,1,0),(4,1)),T=np.array([[0,2,1],[0,3,2]]),uv=np.zeros((4,2)),l=np.zeros((4,2)),w=1,h=1,mat='sea',node='x',lm=1)]
        M2=dict(MATS); M2['sea']=dict(c=(.01,.05,.06),r=.12); 
        views=dict(side=((10,14,250),(4,12,0),52),q=((175,34,120),(10,10,0),50),aft=((-150,52,70),(-50,18,0),50),top=((-10,62,58),(-14,24,0),58),bow=((150,9,42),(60,12,0),50))
        for n in (sys.argv[2].split(',') if len(sys.argv)>2 else views):
            c,l,f=views[n]; bake.preview(f'/tmp/ship-{n}.jpg',P,M2,c,l,f,(1280,620),16,sun=(.45,.55,.7,3.2),sky=.8)
