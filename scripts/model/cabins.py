"""The four cabins. z runs from the corridor door (0) to the sea; x across; the room is centred on x=0."""
import sys, os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *; from furn import *; from mats import M as MATS, hx
import bake
OUT=os.path.join(os.path.dirname(__file__),'../../public/m'); H=2.35
def new(den=130,seed=1): k=Kit(density=den,seed=seed); k.extra['lights']=[]; return k
def shell(k,x0,x1,z0,z1,floor='carpetRoom',walls='wall',ceil='ceil',front=None,back=None,left=True,right=True):
    """floor, ceiling and plain walls with skirting. front/back: list of openings (x0,x1,y0,y1)"""
    k.quad((x0,0,z1),(x1,0,z1),(x1,0,z0),(x0,0,z0),floor); k.quad((x0,H,z0),(x1,H,z0),(x1,H,z1),(x0,H,z1),ceil)
    if left: k.quad((x0,0,z1),(x0,0,z0),(x0,H,z0),(x0,H,z1),walls)
    if right: k.quad((x1,0,z0),(x1,0,z1),(x1,H,z1),(x1,H,z0),walls)
    for z,ops,s in ((z0,front,1),(z1,back,-1)):
        if ops is None: continue
        xs=sorted({x0,x1,*[o[0] for o in ops],*[o[1] for o in ops]})
        for a,b in zip(xs[:-1],xs[1:]):
            m=(a+b)/2; ys=[0,H]; hole=[o for o in ops if o[0]<=m<=o[1]]
            segs=[(0,H)] if not hole else [(0,hole[0][2]),(hole[0][3],H)]
            for c,d in segs:
                if d-c<.005: continue
                q=[(a,c,z),(b,c,z),(b,d,z),(a,d,z)]; k.quad(*(q if s>0 else [q[1],q[0],q[3],q[2]]),walls)
def skirt(k,a,b,mat='walnut',h=.09): 
    a=V(*a);b=V(*b); d=unit((b-a)[None])[0]; L=np.linalg.norm(b-a); m=np.eye(4); m[:3,0]=-d; m[:3,2]=np.cross(V(0,1,0),d); m[:3,3]=(a+b)/2
    with k.at(m=m): k.box(L,h,.018,mat,0,0,.009,b=.004,skip='-z-y',lm=.6)
def cove(k,pts,w=.16,y=H,mat='ceil',led=True,close=False):
    """dropped ceiling edge with hidden light"""
    for a,b in zip(pts[:-1],pts[1:]):
        a=V(a[0],0,a[1]);b=V(b[0],0,b[1]); d=unit((b-a)[None])[0]; n=np.cross(V(0,1,0),d); L=np.linalg.norm(b-a); m=np.eye(4);m[:3,0]=-d;m[:3,2]=n;m[:3,3]=(a+b)/2
        with k.at(m=m):
            k.box(L,.028,w-.004,mat,0,y-.108,w/2-.002,b=.004,lm=.8); k.box(L,.06,.02,mat,0,y-.11,w-.01,b=.004,lm=.6)
            if led: k.quad((-L/2+.02,y-.078,.02),(L/2-.02,y-.078,.02),(L/2-.02,y-.078,.05),(-L/2+.02,y-.078,.05),'led',.1); k.extra['lights'].append(dict(p=(k.M[-1]@np.array([0,y-.07,.06,1]))[:3],w=5.5*L,s=(L*.95,.03),d=(k.M[-1][:3,:3]@V(0,.8,.6)),c=(1,.72,.42)))
def bathroom(k,x0,x1,z0,z1,door_z=None,shower='back'):
    """complete shower room. Open side is +x (sliding door along z)"""
    w=x1-x0;d=z1-z0; t='tileWhite'
    k.quad((x0,.012,z1),(x1,.012,z1),(x1,.012,z0),(x0,.012,z0),'terrazzo'); k.quad((x0,H-.05,z0),(x1,H-.05,z0),(x1,H-.05,z1),(x0,H-.05,z1),'ceil')
    k.quad((x0,0,z1),(x0,0,z0),(x0,H,z0),(x0,H,z1),t); k.quad((x0,0,z0),(x1,0,z0),(x1,H,z0),(x0,H,z0),t); k.quad((x1,0,z1),(x0,0,z1),(x0,H,z1),(x1,H,z1),'marble')
    # inner face of the wall towards the passage, with the door opening
    a,b=door_z; 
    for q0,q1,y0,y1 in ((z0,a,0,H),(b,z1,0,H),(a,b,2.05,H)): k.quad((x1,y0,q0),(x1,y0,q1),(x1,y1,q1),(x1,y1,q0),t)
    # shower at the low-z end
    sw=.88; k.box(.012,2.0,.0+(min(w,1.0)),'clear',x0+sw,.03,z0+min(w,1.0)/2,lm=.05) if False else None
    sz=z0+.86; k.quad((x0+.02,.03,sz),(x1-.62 if w>1.8 else x1-.5,.03,sz),(x1-.62 if w>1.8 else x1-.5,2.02,sz),(x0+.02,2.02,sz),'clear'); k.box(w-.62,.03,.03,'brass',x0+(w-.62)/2,2.02,sz,lm=.3); k.box(.02,2.0,.03,'brass',x1-.62,.03,sz,lm=.3)
    k.quad((x0+.01,.02,sz-.01),(x1-.01,.02,sz-.01),(x1-.01,.02,z0+.01),(x0+.01,.02,z0+.01),'tile'); k.quad((x0+.006,0,sz),(x0+.006,0,z0),(x0+.006,H,z0),(x0+.006,H,sz),'tile'); k.quad((x0,0,z0+.006),(x1,0,z0+.006),(x1,H,z0+.006),(x0,H,z0+.006),'tile')
    with k.at(x0+.5,2.08,z0+.42): k.cyl(.13,.015,'brass',seg=22,lm=.5); k.cyl(.012,.22,'brass',0,.01,0,seg=8,lm=.3)
    k.tube([(x0+.5,1.1,z0+.03),(x0+.5,1.1,z0+.07),(x0+.5,1.8,z0+.07)],.011,'brass',8,.4); k.box(.16,.05,.05,'brass',x0+.5,1.05,z0+.05,b=.01,lm=.4); k.box(.26,.02,.1,'marble',x0+.13,1.15,z0+.06,lm=.4); [k.cyl(.024,.13,'ceramicGreen',x0+.07+.07*i,1.17,z0+.06,seg=10,b=.006,lm=.4) for i in range(3)]
    # vanity against the marble wall
    vw=min(1.15,w-.85); vx=x0+vw/2+.03
    k.box(vw,.05,.50,'marbleGreen',vx,.80,z1-.25,b=.008); k.box(vw-.04,.28,.46,'walnut',vx,.50,z1-.25,b=.006); k.box(vw-.3,.012,.012,'brass',vx,.64,z1-.485,lm=.4)
    with k.at(vx,.85,z1-.26): k.lathe([(.10,0),(.17,.03),(.20,.10),(.205,.125),(.195,.125),(.165,.045),(.02,.02),(.001,.02)],'ceramic',seg=30); k.tube([(0,.0,.19),(0,.22,.19),(0,.25,.16),(0,.25,.06)],.012,'brass',10,.5); k.box(.02,.05,.02,'brass',.1,.0,.19,lm=.4)
    with k.at(vx,1.52,z1-.02,math.pi): round_mirror(k,.34); 
    k.lathe([(.36,0),(.38,0),(.38,.012)],'led',vx,1.52,z1-.012,seg=32,lm=.05,m=rx(-math.pi/2)); k.extra['lights'].append(dict(p=(vx,1.52,z1-.12),w=9,s=(.6,.6),d=(0,0,-1),c=(1,.80,.58)))
    for i in range(3): k.box(.34,.05,.24,'bed',vx-.0,.10+.052*i,z1-.25,b=.018,lm=.6)
    k.cyl(.03,.12,'ceramicGreen',vx+vw/2-.12,.85,z1-.16,seg=12,b=.008,lm=.5); k.cyl(.035,.09,'ceramic',vx+vw/2-.2,.85,z1-.14,seg=12,b=.008,lm=.5)
    # wc
    with k.at(x1-.36 if w>1.8 else x1-.33,0,z1-.30,math.pi): k.box(.38,.22,.10,'wallPanel',0,.9,-.26,lm=.3) if False else None; k.cushion(.36,.30,.50,'ceramic',0,.12,.05,puff=.3,e=3.2,n=12); k.cushion(.37,.035,.46,'lacquer',0,.415,.06,puff=.3,e=3.2,n=12); k.box(.22,.14,.012,'brass',0,.98,-.285,b=.004,lm=.4)
    k.tube([(x1-.05,1.0,z1-.62),(x1-.10,1.0,z1-.62),(x1-.10,1.0,z1-.20),(x1-.05,1.0,z1-.20)],.009,'brass',8,.4) if a>z0+.9 or b<z1-.7 else None
    downlight(k,x0+w*.35,H-.052,(z0+z1)/2+.15,16,1.9); downlight(k,x0+.5,H-.052,z0+.42,11,1.6)
def slide_door(k,x,a,b,open_=.78,mat='walnut'):
    """bathroom door that slides along the passage wall, left mostly open"""
    w=b-a; k.box(.035,2.03,w,mat,x+.024,.01,(a+b)/2+w*open_,b=.004,grain='y',lm=.8); k.box(.03,.05,2*w+.05,'brass',x+.02,2.05,(a+b)/2+w*.5,lm=.3); k.box(.012,.22,.03,'brass',x+.05,.95,a+w*open_+.06,b=.003,lm=.4)
def curtains(k,x0,x1,z,h=2.22,w=.42,mat='curtain',seed=0,sheer=True):
    k.box(x1-x0+.5,.05,.12,'walnut',(x0+x1)/2,h+.02,z+.01,b=.006,lm=.5)
    k.curtain(w,h-.01,mat,x0-.02+w/2-.2,.015,z,seed=seed,depth=.10); k.curtain(w,h-.01,mat,x1+.02-w/2+.2,.015,z,seed=seed+1,depth=.10)
    if sheer:
        for s,x in ((0,x0+.32),(1,x1-.32)): k.curtain(.26,h-.02,'sheer',x,.015,z+.07,seed=seed+4+s,depth=.05,both=False,folds=4)
def glass_wall(k,gx0,gx1,z,rail_h=2.24,sides=True):
    """two sliding panels; the right one is its own node so it can open"""
    mid=(gx0+gx1)/2; f=.055
    k.box(gx1-gx0+.1,.035,.13,'dark',mid,0,z,lm=.5); k.box(gx1-gx0+.1,.06,.13,'dark',mid,rail_h-.01,z,lm=.5)
    for x in (gx0-.02,gx1+.02): k.box(.05,rail_h,.13,'dark',x,0,z,lm=.5)
    def panel(xa,xb,zz):
        for x in (xa+f/2,xb-f/2): k.box(f,rail_h-.05,.045,'dark',x,.035,zz,b=.005,lm=.6)
        for y in (.035,rail_h-.075): k.box(xb-xa-2*f,.06,.045,'dark',(xa+xb)/2,y,zz,b=.005,lm=.6)
        k.quad((xa+f,.09,zz),(xb-f,.09,zz),(xb-f,rail_h-.07,zz),(xa+f,rail_h-.07,zz),'clear')
    panel(gx0,mid+.03,z+.028)
    with k.on('door'): panel(mid-.03,gx1,z-.028); k.box(.022,.30,.05,'brass',mid+.03,.92,z-.075,b=.006,lm=.5)
    for a,b in ((gx0,mid),(mid,gx1)): pass
def balcony(k,x0,x1,z0=6.86,z1=8.58,seat=1,deck='teak'):
    """outside part. The ship model supplies the neighbours"""
    k.quad((x0,-.02,z1+.02),(x1,-.02,z1+.02),(x1,-.02,z0),(x0,-.02,z0),deck,rot=True); hh=2.9-.28-.02
    k.quad((x0,hh-.01,z0),(x1,hh-.01,z0),(x1,hh-.01,z1+.07),(x0,hh-.01,z1+.07),'white'); k.box(x1-x0,.28,.05,'white',(x0+x1)/2,-.30,z1+.05,lm=.4); k.box(x1-x0,.28,.05,'white',(x0+x1)/2,hh-.01,z1+.05,lm=.4)
    for x,s in ((x0,1),(x1,-1)): k.box(.05,hh,z1-z0-.04,'white',x,0,(z0+z1)/2,b=.01); k.box(.03,1.1,.05,'steel',x+s*.05,0,z1-.03,lm=.4)
    k.box(x1-x0,.045,.11,'teak',(x0+x1)/2,1.10,z1-.02,b=.014,lm=.8); k.box(x1-x0,.06,.05,'steel',(x0+x1)/2,.02,z1-.02,lm=.4); n=max(2,round((x1-x0)/1.25))
    for i in range(1,n): k.box(.04,1.1,.045,'steel',x0+(x1-x0)*i/n,0,z1-.02,lm=.4,skip='-y+y')
    for i in range(n): a,b=x0+(x1-x0)*i/n+.035,x0+(x1-x0)*(i+1)/n-.035; k.quad((b,.10,z1-.02),(a,.10,z1-.02),(a,1.08,z1-.02),(b,1.08,z1-.02),'clear'); k.quad((a,.10,z1-.02),(b,.10,z1-.02),(b,1.08,z1-.02),(a,1.08,z1-.02),'clear')
def outer_wall(k,x0,x1,ops,z=6.80,y1=2.6,t=.06):
    """outside face of the cabin wall, seen from the balcony"""
    xs=sorted({x0,x1,*[o[0]-.045 for o in ops],*[o[1]+.045 for o in ops]})
    for a,b in zip(xs[:-1],xs[1:]):
        m=(a+b)/2; hole=any(o[0]-.045<=m<=o[1]+.045 for o in ops)
        for c,d in ([(2.29,y1)] if hole else [(0,y1)]): k.quad((a,c-.02,z+t),(b,c-.02,z+t),(b,d,z+t),(a,d,z+t),'white')
def deck_chair(k,seed=0):
    """balcony armchair in teak and rope"""
    for s in (-1,1): k.box(.05,.03,.62,'teak',s*.33,.60,0,b=.008); k.tube([(s*.33,.60,.27),(s*.34,0,.29)],.018,'teak',8,.5); k.tube([(s*.33,.60,-.27),(s*.34,0,-.33)],.018,'teak',8,.5)
    k.box(.66,.03,.55,'teak',0,.33,0,b=.008,lm=.6); k.cushion(.60,.12,.56,'cushion',0,.355,.02,puff=.4,e=5,n=12,seed=seed)
    with k.at(0,.42,-.24,m=rx(-.25)): k.cushion(.60,.50,.13,'cushion',0,0,-.02,puff=.45,e=5,n=12,seed=seed+1); k.box(.66,.46,.02,'rattanx',0,.03,-.10,b=.005,lm=.5)
    k.pillow(.40,.13,.40,'linenGreen',0,.50,-.08,m=rx(1.15),seed=seed+2)
def desk(k,w=1.5,d=.46,mat='walnut'):
    """wall desk with a round mirror, lamp, stool and small things; wall at -z"""
    k.box(w,.045,d,'marbleGreen',0,.72,0,b=.006); k.box(w-.05,.13,d-.05,mat,0,.59,0,b=.005); k.box(.30,.60,d-.05,mat,-w/2+.18,.0,0,b=.005,grain='y'); k.box(.012,.10,.016,'brass',-w/2+.18,.30,d/2-.01,lm=.4)
    for x in (w/2-.04,): k.box(.03,.60,d-.08,'brass',x,0,0,b=.004,lm=.5)
    for x in np.linspace(-w/2+.5,w/2-.2,2): k.box(.12,.012,.012,'brass',x,.65,d/2-.012,lm=.4)
def wall_mirror_desk(k): round_mirror(k,.34)
def daylight(k,w,h,z=0):
    """the lit wall of the inside cabin"""
    k.quad((-w/2,0,z),(w/2,0,z),(w/2,h,z),(-w/2,h,z),'daywall')
def rug(k,w,d,mat='rug'): k.box(w,.014,d,mat,0,.002,0,b=.005,skip='-y')
def lens(k,x,z): k.cyl(.05,.025,'lacquer',x,H-.025,z,seg=16,b=.006,lm=.4)
def ac(k,x,z,w=.7): 
    k.box(w,.008,.12,'lacquer',x,H-.009,z,lm=.5); [k.box(w-.04,.006,.008,'dark',x,H-.013,z-.045+.018*i,lm=.2) for i in range(6)]

# ================================================================ balcony cabin 3.6 x 6.8
def balcony_cabin():
    k=new(150,1); x0,x1=-1.8,1.8; ZB=6.80; g=(-1.5,1.35); k.extra['portals']=[dict(p=(-.075,1.14,ZB-.03),s=(2.95,2.36),d=(0,0,-1))]
    shell(k,x0,x1,0,ZB,front=[(.42,1.18,0,2.05)],back=[(g[0],g[1],0,2.24)])
    # passage: bathroom on the left, wardrobes on the right
    bx=.34; bathroom(k,x0+.02,bx-.04,.02,2.12,(1.02,1.74)); 
    for a,b,c,d in ((0,1.02,0,H),(1.74,2.18,0,H),(1.02,1.74,2.05,H)): k.quad((bx,c,b),(bx,c,a),(bx,d,a),(bx,d,b),'wallPanel')
    k.quad((bx,0,2.18),(x0,0,2.18),(x0,H,2.18),(bx,H,2.18),'wallPanel') if False else k.quad((x0,0,2.18),(bx,0,2.18),(bx,H,2.18),(x0,H,2.18),'wallGreen')
    k.quad((bx-.05,0,1.02),(bx,0,1.02),(bx,2.05,1.02),(bx-.05,2.05,1.02),'walnut'); k.quad((bx,0,1.74),(bx-.05,0,1.74),(bx-.05,2.05,1.74),(bx,2.05,1.74),'walnut')
    slide_door(k,bx,1.02,1.74,.0-.9 if False else -.92)
    with k.at(1.49,0,1.23,-math.pi/2): wardrobe(k,1.72,2.3,.60,n=3)
    k.box(.60,.05,.9,'walnut',1.49,.0,2.0,lm=.1) if False else None
    with k.at(.80,0,.03): door(k,.76,2.04)
    with k.at(1.02,1.35,2.32): pass
    # bed on the left wall
    zc=3.44
    with k.at(x0+.10,0,zc,math.pi/2): headboard(k,3.0,1.16,14)
    with k.at(x0+1.19,0,zc,math.pi/2): bed(k,1.8,2.02,seed=1)
    for z in (zc-1.16,zc+1.16):
        with k.at(x0+.34,0,z,math.pi/2): nightstand(k)
        with k.at(x0+.30,.485,z): lamp_table(k,h=.44)
    books(k,x0+.40,.482,zc+1.06,2,3,.3); glass_(k,x0+.44,.482,zc-1.05)
    with k.at(x0+.012,1.68,zc,math.pi/2): frame_art(k,1.5,.62,seed=0)
    k.quad((x0+.115,1.175,zc-1.45),(x0+.115,1.175,zc+1.45),(x0+.115,1.19,zc+1.45),(x0+.115,1.19,zc-1.45),'led',.1)
    # desk and screen on the right wall
    with k.at(1.8-.24,0,3.55,-math.pi/2): desk(k,2.0); 
    with k.at(1.785,1.08,3.05,-math.pi/2): tv(k,1.02,.58)
    with k.at(1.795,1.45,4.18,-math.pi/2): round_mirror(k,.30)
    with k.at(1.62,.742,4.38): lamp_table(k,h=.42,r=.13)
    with k.at(1.20,0,3.95,math.pi/2+.35): chair(k,'velvetRust')
    vase(k,1.62,.742,3.72,h=.20,r=.055,seed=4); 
    with k.at(1.58,.742,2.78): k.box(.30,.012,.22,'walnut',b=.004); carafe(k,-.06,.012,0); glass_(k,.07,.012,.05); glass_(k,.08,.012,-.05)
    # sitting corner by the glass
    with k.at(x0+.50,0,5.68,math.pi/2): sofa(k,1.62,.84,seats=2,cush=('linenBuff','linenGreen'))
    with k.at(-.62,0,5.66): coffee(k,.31,.42); 
    books(k,-.68,.42,5.70,2,9,.4); 
    with k.at(-.52,.42,5.58): k.lathe([(.05,0),(.09,.03),(.11,.055),(.105,.055),(.08,.03),(.001,.012)],'ceramicGreen',seg=20,lm=.6)
    with k.at(-.55,0,5.55,.06): rug(k,1.9,1.7)
    with k.at(1.42,0,5.95): plant(k,1.05,.17,15,3)
    with k.at(1.795,1.5,5.55,-math.pi/2): frame_art(k,.46,.62,seed=1)
    curtains(k,g[0],g[1],ZB-.14)
    glass_wall(k,g[0],g[1],ZB)
    outer_wall(k,-1.85,1.85,[g]); balcony(k,-1.82,1.82)
    with k.at(-.98,-.02,7.62,.30): deck_chair(k,1)
    with k.at(.92,-.02,7.62,-.30): deck_chair(k,5)
    with k.at(-.02,-.02,7.78): k.cyl(.24,.03,'teak',0,.44,0,seg=24,b=.006); k.cyl(.02,.44,'dark',seg=8,lm=.4); k.cyl(.16,.015,'dark',seg=18,lm=.4); 
    with k.at(-.02,.455,7.78): glass_(k,.07,0,.03,.12); glass_(k,-.06,0,.06,.12); k.lathe([(.05,0),(.075,.03),(.085,.05),(.08,.05),(.05,.012),(.001,.01)],'ceramic',-.03,0,-.09,seg=18,lm=.6)
    cove(k,[(x0,2.18),(x0,ZB-.25)]); cove(k,[(x1,ZB-.25),(x1,2.2)])
    for x,z in ((.76,.7),(.76,1.7),(.35,2.75),(.35,4.4),(.35,6.0)): downlight(k,x,H-.004,z,13)
    downlight(k,-.02,2.57,7.7,12,1.9); lens(k,.0,3.6); ac(k,.76,1.2,.6)
    for a,b in (((x0,0,2.18),(x0,0,ZB)),((x1,0,ZB),(x1,0,2.12))): skirt(k,a,b)
    k.colliders=[dict(r=[.44,.32,1.14,2.35],y=0),dict(r=[-1.05,1.10,.50,1.72],y=0),dict(r=[.42,2.2,1.08,5.2],y=0),dict(r=[-.18,4.75,1.10,6.62],y=0),dict(r=[-.85,6.05,1.05,6.62],y=0),dict(r=[.10,6.4,1.10,7.2],y=-.02,door=True),dict(r=[-1.45,7.0,1.45,7.22],y=-.02,door=True),dict(r=[-.42,7.0,.42,7.35],y=-.02,door=True),dict(r=[-1.6,8.0,1.6,8.34],y=-.02,door=True),dict(r=[-1.62,7.1,-1.36,8.3],y=-.02,door=True),dict(r=[1.36,7.1,1.62,8.3],y=-.02,door=True)]
    k.extra['meta']=dict(start=dict(x=.74,z=2.35,yaw=2.95,pitch=-.09,fov=68),stops=[dict(id='door',name='From the door',x=.80,z=2.2,yaw=2.92,pitch=-.09),dict(id='bed',name='Bed',x=.72,z=4.85,yaw=.95,pitch=-.18),dict(id='desk',name='Desk',x=.55,z=4.95,yaw=-.72,pitch=-.1),dict(id='window',name='Glass doors',x=.35,z=5.0,yaw=3.14,pitch=-.03),dict(id='bath',name='Bathroom',x=.62,z=1.42,yaw=1.42,pitch=-.1),dict(id='balcony',name='Balcony',x=.0,z=8.1,yaw=3.14,pitch=-.08,out=True)],slide=.0+(g[1]-g[0])/2-.06,look=[[.6,1.25,1.1],[-.6,1.0,6.4]])
    return k
# ================================================================ sea view 3.6 x 6.0
def sea_cabin():
    k=new(150,2); x0,x1=-1.8,1.8; ZB=6.0; g=(-1.25,1.25,.72,2.15); k.extra['portals']=[dict(p=(0,1.435,ZB-.02),s=(2.6,1.52),d=(0,0,-1))]
    shell(k,x0,x1,0,ZB,front=[(.42,1.18,0,2.05)],back=[g])
    bx=.34; bathroom(k,x0+.02,bx-.04,.02,2.02,(1.0,1.70))
    for a,b,c,d in ((0,1.0,0,H),(1.70,2.08,0,H),(1.0,1.70,2.05,H)): k.quad((bx,c,b),(bx,c,a),(bx,d,a),(bx,d,b),'wallPanel')
    k.quad((x0,0,2.08),(bx,0,2.08),(bx,H,2.08),(x0,H,2.08),'wallGreen'); k.quad((bx-.05,0,1.0),(bx,0,1.0),(bx,2.05,1.0),(bx-.05,2.05,1.0),'walnut'); k.quad((bx,0,1.70),(bx-.05,0,1.70),(bx-.05,2.05,1.70),(bx,2.05,1.70),'walnut'); slide_door(k,bx,1.0,1.70,-.92)
    with k.at(1.49,0,1.15,-math.pi/2): wardrobe(k,1.62,2.3,.60,n=3)
    with k.at(.80,0,.03): door(k,.76,2.04)
    zc=3.22
    with k.at(x0+.10,0,zc,math.pi/2): headboard(k,2.92,1.16,14,'linenGreen')
    with k.at(x0+1.17,0,zc,math.pi/2): bed(k,1.6,2.0,'linenRust',('linenGreen','linenBuff'),seed=11)
    for z in (zc-1.06,zc+1.06):
        with k.at(x0+.34,0,z,math.pi/2): nightstand(k)
        with k.at(x0+.30,.485,z): lamp_table(k,h=.44)
    books(k,x0+.42,.482,zc+.96,3,13,.2)
    with k.at(x0+.012,1.68,zc,math.pi/2): frame_art(k,1.3,.56,seed=2)
    k.quad((x0+.115,1.175,zc-1.4),(x0+.115,1.175,zc+1.4),(x0+.115,1.19,zc+1.4),(x0+.115,1.19,zc-1.4),'led',.1)
    with k.at(1.8-.24,0,3.30,-math.pi/2): desk(k,1.7)
    with k.at(1.785,1.08,2.92,-math.pi/2): tv(k,.94,.54)
    with k.at(1.795,1.45,3.92,-math.pi/2): round_mirror(k,.28)
    with k.at(1.62,.742,4.02): lamp_table(k,h=.42,r=.13)
    with k.at(1.18,0,3.55,math.pi/2+.3): chair(k,'velvetBuff')
    vase(k,1.62,.742,3.42,h=.20,r=.055,seed=8)
    with k.at(1.58,.742,2.66): k.box(.30,.012,.22,'walnut',b=.004); carafe(k,-.06,.012,0); glass_(k,.07,.012,.05); glass_(k,.08,.012,-.05)
    # window seat: the depth of the hull becomes a place to sit
    k.box(3.56,.40,.80,'walnut',0,0,ZB-.40,b=.01); k.cushion(2.62,.14,.74,'boucle',0,.40,ZB-.41,puff=.3,e=10,n=16); 
    for sx in (-1,1): k.box(.44,1.92,.78,'walnut',sx*1.57,.42,ZB-.40,b=.006,grain='y'); [k.box(.36,.016,.70,'brass',sx*1.57,.72+.44*i,ZB-.415,lm=.3) for i in range(0)]
    for i,(m,s,x,r) in enumerate((('velvetGreen',.50,-1.02,.3),('linenBuff',.46,-.62,.12),('linenRust',.46,1.0,-.3))): k.pillow(s,.16,s,m,x,.53,ZB-.16,m=rx(-1.1)@ry(r),seed=30+i)
    books(k,.35,.54,ZB-.5,2,21,.5); k.box(.34,.012,.26,'walnut',.72,.545,ZB-.45,r=.2,b=.003,lm=.6); 
    with k.at(.70,.557,ZB-.45): k.lathe([(.03,0),(.04,.03),(.042,.07),(.038,.07),(.034,.02),(.001,.01)],'ceramic',seg=16,lm=.6)
    for (cx,cy,w,h) in ((0,g[2]-.20,2.74,.20),(0,g[3],2.74,.19),(g[0]-.06,g[2],.12,g[3]-g[2]),(g[1]+.06,g[2],.12,g[3]-g[2])): k.box(w,h,.16,'lacquer',cx,cy,ZB+.02,b=.012)
    k.quad((g[1],g[2],ZB+.04),(g[0],g[2],ZB+.04),(g[0],g[3],ZB+.04),(g[1],g[3],ZB+.04),'clear')
    k.box(.36*2+2.5,.05,.05,'brass',0,2.24,ZB-.70,lm=.3) if False else None
    cove(k,[(x0,2.08),(x0,ZB-.82)]); cove(k,[(x1,ZB-.82),(x1,2.0)]); k.quad((-1.34,2.335,ZB-.78),(1.34,2.335,ZB-.78),(1.34,2.335,ZB-.02),(-1.34,2.335,ZB-.02),'walnut')
    for x,z in ((.76,.65),(.76,1.6),(.35,2.55),(.35,4.1),(-.7,5.55),(.7,5.55)): downlight(k,x,H-(.004 if z<5 else .018),z,12)
    with k.at(.15,0,4.55,.02): rug(k,2.3,1.05)
    lens(k,0,3.3); ac(k,.76,1.1,.6); skirt(k,(x0,0,2.08),(x0,0,ZB-.8)); skirt(k,(x1,0,ZB-.8),(x1,0,1.98))
    k.colliders=[dict(r=[.44,.32,1.14,2.35],y=0),dict(r=[-1.05,1.06,.50,1.66],y=0),dict(r=[.36,2.1,1.0,5.05],y=0),dict(r=[-1.5,4.45,1.2,5.05],y=0)]
    k.extra['meta']=dict(start=dict(x=.72,z=2.3,yaw=2.95,pitch=-.1,fov=68),stops=[dict(id='door',name='From the door',x=.80,z=2.2,yaw=2.92,pitch=-.09),dict(id='bed',name='Bed',x=.68,z=4.6,yaw=.95,pitch=-.18),dict(id='desk',name='Desk',x=.3,z=4.75,yaw=-.72,pitch=-.1),dict(id='window',name='Window seat',x=.1,z=4.55,yaw=3.14,pitch=-.05),dict(id='bath',name='Bathroom',x=.62,z=1.36,yaw=1.42,pitch=-.1)],look=[[.6,1.2,1.0],[-.5,1.0,5.8]])
    return k
# ================================================================ inside 3.6 x 5.0
def inside_cabin():
    k=new(150,3); x0,x1=-1.8,1.8; ZB=5.0
    shell(k,x0,x1,0,ZB,front=[(.42,1.18,0,2.05)],back=[(-1.5,1.5,.35,2.1)],walls='wall')
    bx=.34; bathroom(k,x0+.02,bx-.04,.02,1.92,(.98,1.66))
    for a,b,c,d in ((0,.98,0,H),(1.66,1.98,0,H),(.98,1.66,2.05,H)): k.quad((bx,c,b),(bx,c,a),(bx,d,a),(bx,d,b),'wallPanel')
    k.quad((x0,0,1.98),(bx,0,1.98),(bx,H,1.98),(x0,H,1.98),'wallGreen'); k.quad((bx-.05,0,.98),(bx,0,.98),(bx,2.05,.98),(bx-.05,2.05,.98),'walnut'); k.quad((bx,0,1.66),(bx-.05,0,1.66),(bx-.05,2.05,1.66),(bx,2.05,1.66),'walnut'); slide_door(k,bx,.98,1.66,-.92)
    with k.at(1.49,0,1.05,-math.pi/2): wardrobe(k,1.44,2.3,.60,n=3)
    with k.at(.80,0,.03): door(k,.76,2.04)
    zc=3.25
    with k.at(x0+.10,0,zc,math.pi/2): headboard(k,2.5,1.16,12,'velvetGreen')
    with k.at(x0+1.17,0,zc,math.pi/2): bed(k,1.6,2.0,'linenBuff',('linenRust','linenGreen'),seed=21)
    for z in (zc-1.03,zc+1.03):
        with k.at(x0+.34,0,z,math.pi/2): nightstand(k)
        with k.at(x0+.30,.485,z): lamp_table(k,h=.44)
    books(k,x0+.42,.482,zc+.94,2,31,.2)
    with k.at(x0+.012,1.68,zc,math.pi/2): frame_art(k,1.3,.56,seed=3)
    k.quad((x0+.115,1.175,zc-1.2),(x0+.115,1.175,zc+1.2),(x0+.115,1.19,zc+1.2),(x0+.115,1.19,zc-1.2),'led',.1)
    # daylight wall
    k.quad((1.5,.35,ZB+.10),(-1.5,.35,ZB+.10),(-1.5,2.1,ZB+.10),(1.5,2.1,ZB+.10),'daywall')
    for (cx,cy,w,h) in ((0,.31,3.08,.05),(0,2.09,3.08,.05)): k.box(w,h,.16,'walnut',cx,cy,ZB+.03,b=.006)
    for x in (-1.52,1.52): k.box(.05,1.8,.16,'walnut',x,.32,ZB+.03,b=.006,grain='y')
    for x in (-.5,.5): k.box(.03,1.74,.05,'walnut',x,.36,ZB+.0,b=.004,grain='y')
    k.box(3.0,.30,.36,'walnut',0,0,ZB-.18,b=.008); k.box(3.0,.02,.38,'marble',0,.30,ZB-.19,b=.005)
    with k.at(1.2,.32,ZB-.18): plant(k,.5,.10,10,5,'ceramicGreen')
    vase(k,-1.25,.32,ZB-.2,h=.26,r=.07,seed=12); books(k,.55,.32,ZB-.18,3,33,.1)
    with k.at(1.8-.24,0,3.05,-math.pi/2): desk(k,1.6)
    with k.at(1.785,1.08,2.72,-math.pi/2): tv(k,.94,.54)
    with k.at(1.795,1.45,3.64,-math.pi/2): round_mirror(k,.28)
    with k.at(1.62,.742,3.72): lamp_table(k,h=.42,r=.13)
    with k.at(1.18,0,3.30,math.pi/2+.3): chair(k,'velvetGreen')
    with k.at(1.58,.742,2.5): k.box(.30,.012,.22,'walnut',b=.004); carafe(k,-.06,.012,0); glass_(k,.07,.012,.05); glass_(k,.08,.012,-.05)
    cove(k,[(x0,1.98),(x0,ZB)]); cove(k,[(x1,ZB),(x1,1.85)])
    for x,z in ((.76,.6),(.76,1.5),(.35,2.4),(.35,3.8)): downlight(k,x,H-.004,z,12)
    lens(k,0,3.2); ac(k,.76,1.05,.6); skirt(k,(x0,0,1.98),(x0,0,ZB)); skirt(k,(x1,0,ZB),(x1,0,1.8))
    k.colliders=[dict(r=[.44,.32,1.14,2.2],y=0),dict(r=[-1.05,1.04,.50,1.62],y=0),dict(r=[.36,2.0,1.0,4.55],y=0),dict(r=[-1.2,4.36,1.2,4.55],y=0)]
    k.extra['meta']=dict(start=dict(x=.72,z=2.05,yaw=2.85,pitch=-.1,fov=68),stops=[dict(id='door',name='From the door',x=.80,z=2.0,yaw=2.82,pitch=-.10),dict(id='bed',name='Bed',x=.68,z=4.4,yaw=.90,pitch=-.2),dict(id='desk',name='Desk',x=.45,z=4.4,yaw=-.72,pitch=-.1),dict(id='window',name='Daylight wall',x=.55,z=2.9,yaw=3.0,pitch=-.03),dict(id='bath',name='Bathroom',x=.62,z=1.32,yaw=1.42,pitch=-.1)],look=[[.6,1.2,1.0],[-.5,1.0,4.8]])
    return k
# ================================================================ suite 7.3 x 6.8
def suite():
    k=new(120,4); x0,x1=-3.65,3.65; ZB=6.80; g1=(-3.35,-.5); g2=(.35,3.2); k.extra['portals']=[dict(p=((a+b)/2,1.14,ZB-.03),s=(b-a+.1,2.36),d=(0,0,-1)) for a,b in (g1,g2)]
    shell(k,x0,x1,0,ZB,floor='parquet',front=[(-1.18,-.28,0,2.05)],back=[(g1[0],g1[1],0,2.24),(g2[0],g2[1],0,2.24)])
    # bathroom block behind the bed
    bz=2.42; bathroom(k,1.0,3.62,.02,bz-.06,(1.30,2.06)) if False else None
    def bath():
        X0,X1=.95,x1-.02; Z1=bz-.06; t='marble'
        k.quad((X0,.012,Z1),(X1,.012,Z1),(X1,.012,.02),(X0,.012,.02),'terrazzo'); k.quad((X0,H-.05,.02),(X1,H-.05,.02),(X1,H-.05,Z1),(X0,H-.05,Z1),'ceil'); k.quad((X1,0,.02),(X1,0,Z1),(X1,H,Z1),(X1,H,.02),'marbleGreen'); k.quad((X0,0,.02),(X1,0,.02),(X1,H,.02),(X0,H,.02),t); k.quad((X1,0,Z1),(X0,0,Z1),(X0,H,Z1),(X1,H,Z1),t)
        for a,b,c,d in ((.02,1.30,0,H),(2.02,Z1,0,H),(1.30,2.02,2.05,H)): k.quad((X0,c,b),(X0,c,a),(X0,d,a),(X0,d,b),t)
        sx=X1-1.0; k.quad((sx,.03,.03),(sx,.03,1.35),(sx,2.02,1.35),(sx,2.02,.03),'clear'); k.box(.03,.03,1.35,'brass',sx,2.02,.69,lm=.3); k.quad((sx,.022,Z1),(X1,.022,Z1),(X1,.022,.02),(sx,.022,.02),'tile'); 
        with k.at(X1-.5,2.08,.8): k.cyl(.16,.015,'brass',seg=22,lm=.5); k.cyl(.012,.22,'brass',0,.01,0,seg=8,lm=.3)
        k.tube([(X1-.03,1.1,.8),(X1-.07,1.1,.8),(X1-.07,1.8,.8)],.011,'brass',8,.4); k.box(.05,.05,.16,'brass',X1-.05,1.05,.8,b=.01,lm=.4)
        vx=(X0+sx)/2-.1; k.box(1.45,.05,.50,'marbleGreen',vx,.80,.27,b=.008); k.box(1.41,.28,.46,'walnut',vx,.50,.27,b=.006)
        for dx in (-.36,.36):
            with k.at(vx+dx,.85,.29): k.lathe([(.10,0),(.17,.03),(.20,.10),(.205,.125),(.195,.125),(.165,.045),(.02,.02),(.001,.02)],'ceramic',seg=30); k.tube([(0,.0,-.2),(0,.22,-.2),(0,.25,-.17),(0,.25,-.06)],.012,'brass',10,.5)
            with k.at(vx+dx,1.52,.025): round_mirror(k,.29)
            k.extra['lights'].append(dict(p=(vx+dx,1.52,.13),w=8,s=(.5,.5),d=(0,0,1),c=(1,.80,.58)))
        for i in range(3): k.box(.34,.05,.24,'bed',vx,.10+.052*i,.27,b=.018,lm=.6)
        with k.at(vx+.55,0,Z1-.33,math.pi): k.cushion(.36,.30,.50,'ceramic',0,.12,.05,puff=.3,e=3.2,n=12); k.cushion(.37,.035,.46,'lacquer',0,.415,.06,puff=.3,e=3.2,n=12); k.box(.22,.14,.012,'brass',0,.98,-.285,b=.004,lm=.4)
        downlight(k,vx,H-.052,1.1,18,2.0); downlight(k,X1-.5,H-.052,.8,12,1.6)
    bath()
    for a,b,c,d in ((0,1.30,0,H),(2.02,bz,0,H),(1.30,2.02,2.05,H)): k.quad((.90,c,b),(.90,c,a),(.90,d,a),(.90,d,b),'wallPanel')
    k.quad((.90,0,bz),(x1,0,bz),(x1,H,bz),(.90,H,bz),'wallGreen'); k.quad((.90,0,1.30),(.95,0,1.30),(.95,2.05,1.30),(.90,2.05,1.30),'walnut'); k.quad((.95,0,2.02),(.90,0,2.02),(.90,2.05,2.02),(.95,2.05,2.02),'walnut')
    k.box(.035,2.03,.72,'walnut',.872,.01,.92,b=.004,grain='y'); k.box(.03,.05,1.5,'brass',.876,2.05,1.28,lm=.3)
    with k.at(-.73,0,.03): door(k,.86,2.04)
    with k.at(.42,0,.36,0): wardrobe(k,.86,2.3,.60,n=2)
    # bed faces the sea
    bxc=2.12
    with k.at(bxc,0,bz+.02): headboard(k,3.0,1.25,14,'velvetGreen')
    with k.at(bxc,0,bz+1.17): bed(k,1.9,2.05,'linenRust',('linenBuff','linenGreen'),seed=31)
    for x in (bxc-1.22,bxc+1.22):
        with k.at(x,0,bz+.30): nightstand(k,.44,.40)
        with k.at(x,.485,bz+.26): lamp_table(k,h=.48,r=.16)
    books(k,bxc-1.12,.482,bz+.38,2,41,.2); vase(k,bxc+1.33,.482,bz+.38,h=.16,r=.045,seed=44)
    with k.at(bxc,1.72,bz+.012): frame_art(k,1.7,.60,seed=0)
    k.quad((bxc-1.45,1.265,bz+.115),(bxc+1.45,1.265,bz+.115),(bxc+1.45,1.28,bz+.115),(bxc-1.45,1.28,bz+.115),'led',.1)
    with k.at(2.1,0,4.2): rug(k,2.9,2.2,'carpetRoom')
    # bath by the glass
    with k.at(2.98,0,5.98):
        k.box(1.24,.06,1.44,'marble',0,0,-.02,b=.006)
        n=49; a=np.linspace(0,TAU,n); prof=[(.70,.06),(.80,.20),(.90,.42),(1.0,.60),(1.02,.625),(.99,.635),(.93,.61),(.84,.42),(.74,.22),(.45,.16),(.01,.155)]; e=2.7; c=np.sign(np.cos(a))*np.abs(np.cos(a))**(2/e); q=np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)
        G=np.stack([np.stack([c*r*.44,np.full(n,y),-q*r*.66],-1) for r,y in prof],1); k.grid(G,'ceramic',1,True); k.poly(np.stack([c*.385,-q*.585],-1)[:-1],'water',.50,lm=.1)
        k.tube([(-.50,.06,-.35),(-.50,.86,-.35),(-.46,.92,-.33),(-.34,.92,-.26)],.013,'brass',10,.5); k.box(.05,.02,.12,'brass',-.50,.55,-.35,lm=.4)
        k.box(.16,.02,.70,'walnut',0,.64,.12,r=math.pi/2,b=.004); glass_(k,.16,.66,.12,.10); k.box(.18,.05,.12,'bed',-.12,.66,.12,b=.018,lm=.6)
    # slatted screen between the rooms, screen on the living side
    for i in range(15): k.box(.045,H-.10,.09,'walnut',.05,.02,2.62+.125*i,b=.004,grain='y',lm=.7)
    k.box(.10,.04,1.95,'walnut',.05,0,3.49,lm=.4); k.box(.10,.05,1.95,'walnut',.05,H-.12,3.49,lm=.4); k.box(.05,.72,1.30,'walnut',-.02,.86,3.49,b=.005); 
    with k.at(-.055,.90,3.49,-math.pi/2): tv(k,1.18,.66)
    k.box(.34,.36,1.7,'lacquerGreen',-.16,.10,3.49,b=.008); k.box(.36,.02,1.74,'marble',-.16,.46,3.49,b=.004); books(k,-.18,.48,2.95,3,45,.1); vase(k,-.18,.48,4.12,h=.22,r=.06,seed=47)
    # living room
    with k.at(x0+.50,0,4.35,math.pi/2): sofa(k,2.35,.92,'boucle',3,('velvetGreen','linenBuff'),seed=50)
    with k.at(-1.95,0,4.35): coffee(k,.46,.38); 
    books(k,-2.05,.38,4.42,2,51,.5); vase(k,-1.82,.38,4.25,h=.18,r=.06,seed=52)
    with k.at(-1.95,0,5.92,math.pi-.25): armchair(k,'velvetRust',seed=53)
    with k.at(-.92,0,5.35,-math.pi/2-.5): armchair(k,'velvetRust',seed=54)
    with k.at(-1.95,0,4.55): rug(k,3.1,2.8)
    with k.at(x0+.34,0,5.95): plant(k,1.5,.21,20,7)
    with k.at(x0+.28,0,2.92): k.cyl(.14,.025,'brass',b=.006,seg=20,lm=.5); k.cyl(.012,1.42,'brass',0,.02,0,seg=8,lm=.4); k.lathe([(.21,1.32),(.15,1.60)],'shade',seg=26,lm=.3); k.extra['lights'].append(dict(t='POINT',p=(x0+.28,1.45,2.92),w=16,rad=.1,c=(1,.70,.40)))
    with k.at(x0+.012,1.55,4.35,math.pi/2): frame_art(k,1.4,.78,seed=2)
    # table for four and the bar
    with k.at(-2.45,0,1.42):
        round_table(k,.54,.74,False); vase(k,0,.74,0,h=.17,r=.06,seed=61)
        for i in range(4):
            a=i*math.pi/2+math.pi/4
            with k.at(.70*math.sin(a),0,.70*math.cos(a),a+math.pi): chair(k,'velvetGreen')
            setting(k,.33*math.sin(a),.33*math.cos(a),a,60+i)
        k.cyl(.012,.5,'brass',0,H-.5,0,seg=8,lm=.3); k.lathe([(.26,1.58),(.20,1.78),(.05,1.86)],'lacquerGreen',seg=30); k.disc(.24,'shade',y=1.60,seg=24,up=False,lm=.2); k.extra['lights'].append(dict(p=(-2.45,1.56,1.42),w=26,s=(.4,.4),c=(1,.76,.48)))
    with k.at(-3.36,0,2.46,math.pi/2) if False else k.at(-2.55,0,.30): 
        k.box(1.7,.88,.46,'lacquerGreen',0,0,0,b=.006); k.box(1.74,.03,.50,'marbleGreen',0,.88,0,b=.006); [k.box(.012,.6,.02,'brass',x,.15,.235,lm=.4) for x in (-.43,0,.43)]
        for i in range(6): bar_bottle(k,-.62+.105*i,.91,-.08+.03*(i%2),i)
        for i in range(4): wineglass(k,.25+.09*i,.91,.02,h=.19)
        k.box(.30,.012,.22,'brass',.0,.91,.08,b=.004,lm=.5) if False else None
        with k.at(0,1.62,-.27): frame_art(k,1.1,.66,seed=3)
    for a,b in (g1,g2): curtains(k,a,b,ZB-.14,seed=int(a*10)%7)
    # first pair opens
    def fixed(g): 
        n0=len(k.P); glass_wall(k,g[0],g[1],ZB); 
        for p in k.P[n0:]:
            if p['node']=='door': p['node']='room'
    glass_wall(k,g1[0],g1[1],ZB); fixed(g2)
    outer_wall(k,-3.70,3.70,[g1,g2]); balcony(k,-3.67,3.67)
    with k.at(-3.0,-.02,7.66,.35): deck_chair(k,1)
    with k.at(-1.5,-.02,7.66,-.35): deck_chair(k,5)
    with k.at(-2.25,-.02,7.78): k.cyl(.26,.03,'teak',0,.44,0,seg=24,b=.006); k.cyl(.02,.44,'dark',seg=8,lm=.4); k.cyl(.16,.015,'dark',seg=18,lm=.4); glass_(k,.07,.47,.03,.12); glass_(k,-.06,.47,.06,.12)
    with k.at(1.75,-.02,7.72):
        k.box(1.25,.035,.70,'teak',0,.70,0,b=.008); [k.tube([(sx*.54,.70,sz*.27),(sx*.56,0,sz*.29)],.02,'teak',8,.5) for sx in (-1,1) for sz in (-1,1)]
        with k.at(-.92,0,0,math.pi/2): chair(k,'cushion','teak')
        with k.at(.92,0,0,-math.pi/2): chair(k,'cushion','teak')
        vase(k,0,.735,0,h=.14,r=.05,seed=70); 
    cove(k,[(x0,.55),(x0,ZB-.25)]); cove(k,[(x1,ZB-.25),(x1,bz)]); cove(k,[(x1,bz),(.90,bz)])
    for x,z in ((-.73,.9),(-.4,2.2),(-1.95,3.0),(-2.8,3.6),(-2.8,5.2),(-1.0,5.9),(.55,3.0),(.62,4.6),(2.1,5.3),(3.0,6.0)): downlight(k,x,H-.004,z,13)
    for x in (-2.3,1.75): downlight(k,x,2.57,7.7,14,1.9)
    lens(k,-1.6,2.6); lens(k,1.6,4.6); ac(k,-.4,1.4,.9); ac(k,1.4,5.6,.9)
    skirt(k,(x0,0,.55),(x0,0,ZB)); skirt(k,(x1,0,ZB),(x1,0,bz))
    k.colliders=[dict(r=[-1.25,.32,-.05,2.3],y=0),dict(r=[-.65,.8,.75,2.5],y=0),dict(r=[-1.45,1.9,-.45,3.2],y=0),dict(r=[-1.35,2.8,-.50,4.95],y=0),dict(r=[.72,1.36,2.3,1.96],y=0),dict(r=[.28,2.3,.75,6.55],y=0),dict(r=[-.62,4.72,.75,6.55],y=0),dict(r=[.6,4.85,2.2,6.55],y=0),dict(r=[-3.2,6.25,.6,6.55],y=0),dict(r=[-2.95,5.05,-2.45,6.5],y=0),dict(r=[-1.75,6.3,-.75,7.2],y=-.02,door=True),dict(r=[-3.4,7.0,3.4,7.24],y=-.02,door=True),dict(r=[-3.4,8.06,3.4,8.34],y=-.02,door=True),dict(r=[-.95,7.1,.5,8.3],y=-.02,door=True)]
    k.extra['meta']=dict(start=dict(x=-.70,z=1.85,yaw=2.75,pitch=-.09,fov=70),stops=[dict(id='living',name='Living room',x=-.75,z=2.35,yaw=2.45,pitch=-.1),dict(id='table',name='Table for four',x=-1.0,z=4.3,yaw=.42,pitch=-.14),dict(id='bed',name='Bedroom',x=.55,z=5.9,yaw=-.50,pitch=-.12),dict(id='bath',name='Bath by the glass',x=1.0,z=4.95,yaw=-2.10,pitch=-.2),dict(id='wash',name='Bathroom',x=1.15,z=1.66,yaw=-1.1,pitch=-.12),dict(id='balcony',name='Balcony',x=-.3,z=7.9,yaw=2.75,pitch=-.08,out=True)],slide=(g1[1]-g1[0])/2-.06,look=[[-.5,1.35,1.0],[-1.4,1.0,6.4]])
    return k
ROOMS=dict(balcony=balcony_cabin,sea=sea_cabin,inside=inside_cabin,suite=suite)
if __name__=='__main__':
    mode,which=sys.argv[1],sys.argv[2].split(',')
    for n in which:
        k=ROOMS[n](); print(n,'tris',k.tris(),'patches',len(k.P),flush=True)
        if mode=='preview':
            M2=dict(MATS); M2['daywall']=dict(c=(1,1,1),e=1.1,ec=(.75,.88,1)); M2['screen']=dict(c=(.01,.01,.01),r=.1); M2['mirror']=dict(c=(.8,.8,.8),r=.02,m=1); M2['sheer']=dict(c=(.9,.9,.9),glass=1)
            v=dict(balcony=[((.80,1.6,1.7),(-.35,.95,6.8),78),((.5,1.6,6.3),(-.7,.8,2.4),78)],sea=[((.80,1.6,1.7),(-.35,.95,6.0),78),((1.0,1.6,5.0),(-1.0,.7,2.4),78)],inside=[((.80,1.6,1.5),(-.45,.95,5.0),80)],suite=[((-.6,1.6,1.6),(-1.8,.9,6.8),82),((.5,1.6,6.4),(2.4,.8,2.4),80)])[n]
            for i,(c,l,f) in enumerate(v): bake.preview(f'/tmp/r-{n}{i}.jpg',k.P,M2,c,l,f,(1120,630),int(sys.argv[3]) if len(sys.argv)>3 else 24,k.extra['lights'],sky=2.2,exposure=.6)
        else:
            if n=='inside': MATS['daywall']=dict(c=(1,1,1),nobake=1,day=1)
            bake.finish(k,n,MATS,OUT,size=2048,spp=int(sys.argv[3]) if len(sys.argv)>3 else 96,density=150,sea=(.20,.24,.26))
