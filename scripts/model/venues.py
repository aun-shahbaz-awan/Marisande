"""The five places on board that can be walked through. Each is drawn round its own origin, x to the bow."""
import sys, os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *; from furn import *; from mats import M as MATS, hx; from hull import *
import bake
OUT=os.path.join(os.path.dirname(__file__),'../../public/m')
def new(den=60,seed=1): k=Kit(density=den,seed=seed); k.extra['lights']=[]; k.extra['portals']=[]; return k
def W_(k,x,y,z,w,h,d): k.extra['portals'].append(dict(p=(x,y,z),s=(w,h),d=d))
def L_(k,p,w,s=(.4,.4),d=(0,-1,0),c=(1,.78,.52),**q): k.extra['lights'].append(dict(p=(k.M[-1]@np.array([*p,1.]))[:3],w=w,s=s,d=k.M[-1][:3,:3]@V(*d),c=c,**q))
def spot(k,x,y,z,w=40,a=1.2,d=(0,-1,0),c=(1,.80,.56),show=True): 
    if show: 
        with k.at(x,y,z,m=rx(math.pi)): k.disc(.085,'brass',y=.004,seg=14,r2=.06,lm=.2); k.disc(.06,'bulb',y=.002,seg=10,lm=.1)
    k.extra['lights'].append(dict(t='SPOT',p=(k.M[-1]@np.array([x,y-.03,z,1.]))[:3],w=w,a=a,bl=.8,rad=.05,d=k.M[-1][:3,:3]@V(*d),c=c))
def ring(r,n=64,a0=0,a1=TAU,cx=0,cz=0): t=np.linspace(a0,a1,n+1); t=t[:-1] if abs(a1-a0-TAU)<1e-6 else t; return np.stack([cx+r*np.cos(t),cz+r*np.sin(t)],-1)
def balustrade(k,path,y,h=1.08,close=False,glass=True,cap='brass',post=1.4):
    A=np.asarray(path,float); B_=np.concatenate([A,A[:1]]) if close else A; P=lambda hh:np.stack([A[:,0],np.full(len(A),y+hh),A[:,1]],-1)
    k.sweep([(-.035,-.02),(.035,-.02),(.035,.025),(-.035,.025)],P(h),cap,.5,close=close); k.sweep([(-.03,0),(.03,0),(.03,.09),(-.03,.09)],P(0),'bronze',.4,close=close)
    for a,b in zip(B_[:-1],B_[1:]):
        if glass: k.quad((a[0],y+.09,a[1]),(b[0],y+.09,b[1]),(b[0],y+h-.02,b[1]),(a[0],y+h-.02,a[1]),'clear'); k.quad((b[0],y+.09,b[1]),(a[0],y+.09,a[1]),(a[0],y+h-.02,a[1]),(b[0],y+h-.02,b[1]),'clear')
def bar(k,L,seed=0,h=1.1,front='lacquerGreen',top='marbleGreen',shelves=True,stools=0,back=True):
    """bar along local x, guests on +z side; back-bar at -z"""
    k.box(L,h-.05,.55,front,0,0,0,b=.01); n=int(L/.28)
    for i in range(n): k.lathe([(.055,.12),(.055,h-.12)],front,-L/2+L*(i+.5)/n,0,.275,seg=8,a0=-math.pi,a1=0,lm=.7)
    k.box(L+.1,.05,.75,top,0,h-.05,.03,b=.012); k.box(L,.10,.60,'black',0,0,0,lm=.3); k.tube([(-L/2+.1,.18,.42),(L/2-.1,.18,.42)],.022,'brass',8,.5); k.quad((-L/2,h-.075,.33),(L/2,h-.075,.33),(L/2,h-.06,.33),(-L/2,h-.06,.33),'led',.1); L_(k,(0,h-.12,.42),5*L,(L,.03),(0,-1,.5))
    if back:
        k.box(L,.95,.5,front,0,0,-1.55,b=.008); k.box(L,.04,.54,top,0,.95,-1.55,b=.006)
        if shelves:
            k.quad((-L/2,1.0,-1.78),(L/2,1.0,-1.78),(L/2,2.55,-1.78),(-L/2,2.55,-1.78),'mirror')
            for j,y in enumerate((1.0,1.45,1.90,2.35)):
                if j: k.box(L,.03,.26,'walnut',0,y,-1.66,b=.004,lm=.7); k.quad((-L/2,y-.002,-1.60),(L/2,y-.002,-1.60),(L/2,y-.002,-1.57),(-L/2,y-.002,-1.57),'led',.1) if False else None
                L_(k,(0,y+.42,-1.62),2.6*L,(L,.05))
                if j<3:
                    for i in range(int(L/.135)):
                        if (i*7+j*3)%11>1: bar_bottle(k,-L/2+.1+i*.135,y+.03 if j else .99,-1.67+.03*((i*5)%3-1),i*3+j)
            for x in np.linspace(-L/2,L/2,max(2,int(L/1.3)+1)): k.box(.045,1.6,.28,'walnut',x,.98,-1.66,b=.004,grain='y',lm=.7)
    for i in range(stools): 
        with k.at(-L/2+L*(i+.5)/stools,0,.80,.2*math.sin(i*2.1)): k.inst('stool')
def group(k,x,z,mat='velvetRust',r=0,n=3,rad=1.12,seed=0,rugm='rug',top='marbleGreen'):
    """low table with tub chairs"""
    with k.at(x,0,z,r):
        coffee(k,.42,.40,top); k.lathe([(1.9,.003),(1.9,.016),(1.88,.018)],rugm,seg=48,lm=.6); k.disc(1.88,rugm,y=.018,seg=48)
        vase(k,.08,.40,.05,h=.17,r=.055,seed=seed); books(k,-.18,.40,-.06,2,seed,.4)
        for i in range(n):
            a=i*TAU/n+.3; 
            with k.at(rad*math.sin(a),.012,rad*math.cos(a),a+math.pi): k.inst('tub_'+mat)
def protos(k,names):
    for n in names:
        with k.proto(n):
            if n.startswith('tub_'): armchair(k,n[4:])
            elif n=='stool': stool(k)
            elif n.startswith('chair_'): chair(k,n[6:])
            elif n=='plant': plant(k,1.6,.26,22,9)
            elif n=='plant2': plant(k,1.1,.20,16,5,'ceramicGreen')
            elif n=='bed': lounge_bed(k)
            elif n=='setting': setting(k,0,0,0,3,0)
            elif n=='wing':
                for sg in (-1,1):
                    for q,m in (((0,.0,0),(.14*sg,.13,.02),(.085*sg,-.045,0)),'brass'),(((.14*sg,.13,.02),(.30*sg,-.05,-.03),(.085*sg,-.045,0)),'frost'):
                        a,b,c=map(np.array,q); k.quad(a,b,c,c,m,.3); k.quad(c,c,b,a,m,.3) if False else k.quad(b,a,c,c,m,.3)
                k.rod((0,0,0),(0,.02,0),.012,'bulb',6,.1)
# ================================================================ atrium: 20.2 x 22, three decks
def atrium():
    k=new(46,11); X0,X1,Z=-10.1,10.1,10.9; h1,h2,HT=3.4,7.0,9.62; R=6.3
    protos(k,['tub_velvetRust','tub_velvetGreen','stool','plant','wing'])
    # floor: terrazzo with a ring of green marble and a brass compass
    sq=[(X0,-Z),(X1,-Z),(X1,Z),(X0,Z)]; k.poly(sq,'terrazzo',0,[ring(5.2)]); k.poly(ring(5.2),'marbleGreen',0,[ring(4.75)]); k.poly(ring(4.75),'marble',0,[ring(2.45)]); k.poly(ring(2.45),'marbleGreen',0)
    for i in range(16):
        a=i*TAU/16; L=4.6 if i%4==0 else 3.7 if i%2==0 else 3.1; w=.30 if i%2==0 else .16; d=V(math.cos(a),0,math.sin(a)); s=V(-math.sin(a),0,math.cos(a)); b=d*2.5
        for sg,m in ((1,'brass'),(-1,'marbleGreen')): k.quad(b+V(0,.004,0),b+s*w*sg+V(0,.004,0),d*L+V(0,.004,0),d*L+V(0,.004,0),m,.6) if sg<0 else k.quad(b+s*w*sg+V(0,.004,0),b+V(0,.004,0),d*L+V(0,.004,0),d*L+V(0,.004,0),m,.6)
    # upper floors with round openings
    for y,fl in ((h1,'carpet'),(h2,'carpet')):
        k.poly(sq,fl,y,[ring(R+.45)]); k.poly(ring(R+.45),'marble',y,[ring(R)]); k.poly(sq,'ceil',y-.38,[ring(R+.25)],up=False); k.wall(ring(R),y-.30,y,'walnut',True,out=False,smooth=.5) if False else None
        t=np.linspace(0,TAU,97); G=np.array([[(rr*math.cos(a),yy,rr*math.sin(a)) for rr,yy in ((R,y),(R,y-.26),(R+.10,y-.30))] for a in t]); k.grid(G,'walnut',.8,True); 
        G=np.array([[(rr*math.cos(a),yy,rr*math.sin(a)) for rr,yy in ((R+.10,y-.30),(R+.25,y-.30))] for a in t]); k.grid(G,'led',.05,True); G=np.array([[(rr*math.cos(a),yy,rr*math.sin(a)) for rr,yy in ((R+.25,y-.30),(R+.25,y-.38))] for a in t]); k.grid(G,'ceil',.3,True)
        for i in range(20): a=i*TAU/20; L_(k,((R+.17)*math.cos(a),y-.33,(R+.17)*math.sin(a)),16,(.9,.12))
        # leave a gap where the stair arrives
        ga={h1:math.radians(200),h2:math.radians(40)}[y]; t=np.linspace(ga+.30,ga+TAU-.02,90) if y==h1 else np.linspace(ga+.30,ga+TAU-.02,90); balustrade(k,np.stack([(R+.12)*np.cos(t),(R+.12)*np.sin(t)],-1),y)
    k.poly(sq,'ceil',HT,[ring(4.6)],up=False); G=np.array([[(4.6*math.cos(a),yy,4.6*math.sin(a)) for yy in (HT,HT+.32)] for a in np.linspace(0,TAU,65)]); k.grid(G,'ceil',.5,True); k.poly(ring(4.6),'lacquerGreen',HT+.32,up=False); G=np.array([[(rr*math.cos(a),HT+.02,rr*math.sin(a)) for rr in (4.6,4.72)] for a in np.linspace(0,TAU,65)]); 
    for i in range(12): a=i*TAU/12; L_(k,(4.3*math.cos(a),HT+.05,4.3*math.sin(a)),20,(.9,.1),(-math.cos(a)*.6,.8,-math.sin(a)*.6))
    # walls. fore and aft are solid, the sides are windows
    for y0,y1 in ((0,h1-.38),(h1,h2-.38),(h2,HT)):
        k.quad((X1,y0,-Z),(X1,y0,Z),(X1,y1,Z),(X1,y1,-Z),'wallGreen'); k.quad((X0,y0,Z),(X0,y0,-Z),(X0,y1,-Z),(X0,y1,Z),'wallPanel')
        for x,s in ((X0,1),(X1,-1)):
            for z in np.linspace(-Z,Z,13): k.box(.06,y1-y0,.10,'walnut',x+s*.03,y0,z,b=.006,grain='y',lm=.7)
            k.box(.05,.16,2*Z,'walnut',x+s*.025,y0,0,b=.006,lm=.6)
        for sg in (-1,1):
            n=8; w=(X1-X0)/n
            if y0<h2:
                a,b=(y0+.45,min(y0+2.75,y1-.2)); W_(k,0,(a+b)/2,sg*(Z-.17),X1-X0,b-a,(0,0,-sg))
                for q0,q1 in ((y0,a),(b,y1)): q=[(X0,q0,sg*Z),(X1,q0,sg*Z),(X1,q1,sg*Z),(X0,q1,sg*Z)]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),'walnut')
                for i in range(n+1): k.box(.34 if 0<i<n else .2,b-a,.22,'walnut',X0+w*i,a,sg*(Z-.04),b=.01,grain='y',lm=.7)
                for i in range(n): xx=X0+w*(i+.5); q=[(xx-w/2,a,sg*(Z+.02)),(xx+w/2,a,sg*(Z+.02)),(xx+w/2,b,sg*(Z+.02)),(xx-w/2,b,sg*(Z+.02))]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),'clear')
                k.box(X1-X0,.04,.42,'marble',0,a-.02,sg*(Z-.20),b=.008,lm=.7)
            else:
                q=[(X0,y0,sg*Z),(X1,y0,sg*Z),(X1,y1,sg*Z),(X0,y1,sg*Z)]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),'wallPanel')
                for x in (-6,0,6):
                    with k.at(x,y0+1.45,sg*(Z-.01),0 if sg<0 else math.pi): frame_art(k,2.2,1.1,seed=int(x+6)//6+(sg>0))
    # eight columns
    for i in range(8):
        a=(i+.5)*TAU/8; x,z=7.55*math.cos(a),7.55*math.sin(a)
        for y0,y1 in ((0,h1-.38),(h1,h2-.38),(h2,HT)):
            n=16; t=np.linspace(0,TAU,n*4+1); rr=.24+.014*np.abs(np.sin(t*n/2)); G=np.array([[(x+q*math.cos(b),y,z-q*math.sin(b)) for y in (y0+.18,y1-.10)] for b,q in zip(t,rr)]); k.grid(G,'lacquerGreen',.8,True); k.cyl(.29,.18,'brass',x,y0,z,seg=28,b=.02,lm=.6); k.cyl(.29,.10,'brass',x,y1-.10,z,seg=28,lm=.5)
    # the stair: one helix, two flights
    r0,r1=2.7,4.35
    def flight(y0,y1,a0,a1,n):
        t=np.linspace(a0,a1,n+1); dy=(y1-y0)/n
        for i in range(n):
            a,b=t[i],t[i+1]; y=y0+dy*(i+1); P=lambda r,q,yy:(r*math.cos(q),yy,r*math.sin(q)); m='marble'; o=(b-a)*.12*(1 if True else 0)
            a_=a-o
            f=(b>a); q=[P(r0,a_,y),P(r1,a_,y),P(r1,b,y),P(r0,b,y)]; k.quad(*(q[::-1] if f else q),m); 
            q=[P(r0,a_,y-dy-.0),P(r1,a_,y-dy-.0),P(r1,a_,y),P(r0,a_,y)]; k.quad(*q if not f else [q[1],q[0],q[3],q[2]],m,.8); 
            q=[P(r1,a_,y-.05),P(r0,a_,y-.05),P(r0,a_,y-.035),P(r1,a_,y-.035)]
        yy=np.linspace(y0,y1,n+1); 
        for r,sg in ((r0,-1),(r1,1)):
            G=np.array([[(r*math.cos(q),v-.24+h,r*math.sin(q)) for h in (0,.45)] for q,v in zip(t,yy)]); k.grid(G,'lacquerGreen'); k.grid(G[::-1],'lacquerGreen')
            G=np.array([[((r+d)*math.cos(q),v+.21,(r+d)*math.sin(q)) for d in (-.03,.03)] for q,v in zip(t,yy)]); k.grid(G,'brass',.4); k.grid(G[::-1],'brass',.2)
            for i in range(n): a,b=t[i],t[i+1]; q=[(r*math.cos(a),yy[i]+.22,r*math.sin(a)),(r*math.cos(b),yy[i+1]+.22,r*math.sin(b)),(r*math.cos(b),yy[i+1]+1.0,r*math.sin(b)),(r*math.cos(a),yy[i]+1.0,r*math.sin(a))]; k.quad(*q,'clear'); k.quad(q[1],q[0],q[3],q[2],'clear')
            k.tube(np.stack([r*np.cos(t),yy+1.02,r*np.sin(t)],-1),.028,'brass',10,.6)
        G=np.array([[(r*math.cos(q),v-.24,r*math.sin(q)) for r in np.linspace(r0,r1,3)] for q,v in zip(t,yy)]); k.grid(G,'walnut',.7); k.grid(G[::-1],'walnut',.7)
        for i in range(2,n,4): q=(t[i]+t[i+1])/2; L_(k,((r0+r1)/2*math.cos(q),yy[i]-.30,(r0+r1)/2*math.sin(q)),7,(.5,.1))
    A=math.radians; flight(0,h1,A(-20),A(200),20); flight(h1,h2,A(200)+.0,A(200)+A(200),21)
    # landings that join the helix to the floors
    for y,a in ((h1,A(200)),(h2,A(40))):
        t=np.linspace(a,a+.30,5); 
        G=np.array([[(r*math.cos(q),y,r*math.sin(q)) for r in (r0,R+.02)] for q in t]); k.grid(G[::-1],'marble',flip=False); G2=G-V(0,.24,0); k.grid(G2,'walnut',.7)
        for q in (t[0],t[-1]): S=np.array([[(r*math.cos(q),y-.24+h,r*math.sin(q)) for h in (0,.24)] for r in (r1 if q==t[0] else r0,R+.02)]); k.grid(S,'lacquerGreen',.6); k.grid(S[::-1],'lacquerGreen',.6)
        balustrade(k,[(r*math.cos(t[-1]),r*math.sin(t[-1])) for r in (r0 if y==h2 else r1,R+.1)],y); balustrade(k,[(r*math.cos(t[0]),r*math.sin(t[0])) for r in (r1+.05,R+.1)],y)
        if y==h2: balustrade(k,[(r0*math.cos(q),r0*math.sin(q)) for q in t],y)
    # the flock: eighty folded wings falling through three decks, lit from inside
    g=np.random.default_rng(6)
    for i in range(84):
        u=i/84; a=u*TAU*3.2; r=.35+1.55*math.sin(u*math.pi)**.8*(.75+.35*g.random()); y=2.7+u*6.3+g.normal(0,.12); x,z=r*math.cos(a),r*math.sin(a); k.inst('wing',x,y,z,a+math.pi/2+g.normal(0,.4),1.0+.5*g.random()); k.rod((x,y+.02,z),(x,HT+.3,z),.0035,'dark',4,.05)
        if i%4==0: k.extra['lights'].append(dict(t='POINT',p=V(x,y,z),w=15,rad=.12,c=(1,.76,.48)))
    # aft: the bar. forward: lifts and the welcome desk
    with k.at(X0+2.05,0,0,math.pi/2): bar(k,8.6,stools=9)
    k.box(2.6,.10,9.4,'walnut',X0+1.5,2.72,0,b=.01); 
    for z in np.linspace(-3.8,3.8,6): spot(k,X0+2.3,2.72,z,30,1.2); k.lathe([(.11,.0),(.13,.05),(.05,.20)],'brass',X0+2.75,2.10,z,seg=18,lm=.5); k.disc(.10,'bulb',X0+2.75,2.105,z,seg=12,up=False,lm=.1); k.rod((X0+2.75,2.28,z),(X0+2.75,2.74,z),.006,'brass',6,.2); k.extra['lights'].append(dict(t='SPOT',p=V(X0+2.75,2.08,z),w=16,a=1.6,bl=.7,rad=.06,d=V(0,-1,0),c=(1,.76,.48)))
    for z in (-5.2,-2.9,2.9,5.2):
        for y0 in (0,h1,h2):
            k.box(.10,2.55,1.75,'brass',X1-.05,y0,z,b=.01,lm=.6); 
            for s in (-1,1): k.box(.06,2.25,.70,'bronze',X1-.10,y0+.04,z+s*.36,b=.006,lm=.7)
            k.box(.03,.12,.12,'led',X1-.115,y0+2.36,z,lm=.05); k.box(.02,.16,.08,'brass',X1-.03,y0+1.15,z+1.05,lm=.4)
    with k.at(X1-2.0,0,0,-math.pi/2): k.box(3.0,1.05,.7,'marbleGreen',0,0,0,b=.012); k.box(3.1,.05,.82,'walnut',0,1.05,0,b=.012); vase(k,1.1,1.10,0,h=.34,r=.09,seed=71); lamp_table(k) if False else None; k.quad((-1.45,.05,.36),(1.45,.05,.36),(1.45,.07,.36),(-1.45,.07,.36),'led',.1)
    with k.at(X1-.06,1.55,0,-math.pi/2): frame_art(k,2.2,1.1,seed=2)
    # seats, piano, plants
    group(k,-4.2,7.9,'velvetRust',.2,3,seed=1); group(k,3.8,8.2,'velvetGreen',1.0,3,seed=2); group(k,-4.4,-8.0,'velvetGreen',.7,3,seed=3)
    with k.at(4.9,0,-7.75,-2.15): piano(k)
    for x,z in ((9.1,9.8),(9.1,-9.8),(-9.2,9.8),(-9.2,-9.8),(.1,10.0),(.1,-10.0)): k.inst('plant',x,0,z,x+z,1.05)
    for y in (h1,h2):
        for x,z in ((8.6,9.7),(-8.6,9.7),(8.6,-9.7),(-8.6,-9.7)): k.inst('plant',x,y,z,x*z,1.0)
        for x,z,r in ((0,9.0,0),(0,-9.0,math.pi)):
            with k.at(x,y,z,r): coffee(k,.36,.40); [k.inst('tub_velvetRust' if y==h1 else 'tub_velvetGreen',sx*1.05,0,.0,-sx*math.pi/2) for sx in (-1,1)]
        for i in range(16):
            a=(i+.5)*TAU/16; spot(k,8.6*math.cos(a),y-.385,8.6*math.sin(a),26)
    for i in range(16): a=(i+.5)*TAU/16; spot(k,8.6*math.cos(a),HT-.004,8.6*math.sin(a),34)
    k.colliders=[dict(arc=[0,0,5.05,6.9,0,TAU],y=0),dict(r=[-7.0,5.0,7.6,6.4],y=0),dict(r=[-7.0,-6.4,7.6,-5.0],y=0),dict(r=[-6.42,-6.4,-5.1,6.4],y=0),dict(r=[5.0,-6.4,6.42,6.4],y=0),dict(r=[6.3,-2.3,7.2,2.3],y=0),dict(r=[-1.6,6.2,1.3,9.2],y=0),dict(r=[-1.6,-9.2,1.9,-6.2],y=0),
      dict(arc=[0,0,2.95,4.1,A(-20),A(200)],y=0,y1=h1),dict(arc=[0,0,2.95,6.5,A(-46),A(-18)],y=0),dict(arc=[0,0,2.95,6.9,A(199),A(200)+.27],y=h1),dict(arc=[0,0,6.72,7.15,0,TAU],y=h1),dict(arc=[0,0,2.95,4.1,A(200),A(400)],y=h1,y1=h2),dict(arc=[0,0,2.95,6.9,A(39.5),A(40)+.27],y=h2),dict(arc=[0,0,6.72,7.15,0,TAU],y=h2)]
    k.extra['meta']=dict(start=dict(x=6.6,z=3.4,yaw=1.18,pitch=.16,fov=74),stops=[dict(id='foot',name='Foot of the stair',x=6.3,z=2.6,yaw=1.2,pitch=.2),dict(id='bar',name='Atrium bar',x=-4.9,z=.2,yaw=1.80,pitch=-.05),dict(id='piano',name='Piano',x=4.0,z=-5.1,yaw=-.16,pitch=-.17),dict(id='gallery',name='Promenade gallery',x=-.4,z=6.95,yaw=.1,pitch=-.22,y=h1),dict(id='top',name='Top landing',x=2.4,z=-6.5,yaw=3.0,pitch=-.5,y=h2)],look=[[0,3.2,0],[-6,1.4,0],[4.5,1.2,-7.8]])
    return k
def piano(k):
    """grand piano, lid up"""
    C=np.array([(.74,-.50),(.735,-.86),(.62,-1.16),(.40,-1.38),(.16,-1.56),(-.06,-1.80),(-.30,-2.02),(-.54,-2.08),(-.70,-1.98),(-.74,-1.78)]); Q=np.concatenate([C[:1]*2-C[1:2],C,C[-1:]*2-C[-2:-1]]); S=[]
    for a,b,c,d in zip(Q[:-3],Q[1:-2],Q[2:-1],Q[3:]):
        for t in np.linspace(0,1,5)[:-1]: S.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    P=np.concatenate([[(-.74,.0),(.74,.0)],np.array(S),C[-1:]]); P=np.stack([P[:,0],-P[:,1]],-1)[::-1]
    k.slab(P,.66,.95,'brass','blackGloss','black',smooth=.7); k.sweep([(-.022,0),(.022,0),(.022,.13),(-.022,.13)],np.stack([P[:,0]*.972,np.full(len(P),.94),P[:,1]*.985+.012],-1),'blackGloss',.8,close=True)
    for i in range(22): x=-.62+i*.056; L=1.62-(i/21)**1.25*1.02; k.rod((x*.92,.985,.34),(x*.96-.05,.985,.34+L),.0035,'chrome',4,.2)
    k.box(1.36,.035,.05,'ebony',0,.965,.36,b=.006,lm=.6)
    with k.at(-.74,1.075,0,m=rz(.60)): Q=P+V(.74,0); k.slab(Q,0,.022,'blackGloss','blackGloss','blackGloss',smooth=.7)
    k.rod((.60,1.05,.75),(.33,1.80,.75),.012,'blackGloss',6,.3); k.box(1.40,.10,.30,'blackGloss',0,.66,-.14,b=.008); k.box(1.26,.012,.15,'ceramic',0,.765,-.20,lm=.7); k.box(1.44,.035,.02,'blackGloss',0,.745,-.30,b=.006,lm=.6)
    for sx in (-1,1): k.box(.075,.17,.30,'blackGloss',sx*.70,.76,-.14,b=.02,lm=.7)
    for i in range(36): 
        if i%7 not in (2,6): k.box(.013,.016,.09,'black',-.61+i*.0345,.777,-.165,lm=.3)
    with k.at(0,1.07,.20,m=rx(-.28)): k.box(.86,.30,.018,'blackGloss',0,0,0,b=.005); k.box(.42,.27,.006,'paper',0,.01,-.018,lm=.7)
    for x,z in ((-.6,.16),(.6,.16),(-.40,1.72)): k.lathe([(.035,.02),(.03,.1),(.055,.45),(.065,.66)],'blackGloss',x,0,z,seg=14,lm=.5); k.cyl(.035,.03,'brass',x,0,z,seg=12,lm=.3)
    for sx in (-1,1): k.rod((sx*.05,.66,.20),(sx*.09,.10,.14),.013,'blackGloss',6,.3)
    k.box(.30,.05,.12,'blackGloss',0,.07,.14,b=.01,lm=.5); [k.box(.035,.012,.13,'brass',x,.075,.03,b=.004,lm=.3) for x in (-.09,0,.09)]
    k.cushion(.80,.09,.36,'leather',0,.43,-.72,puff=.3,e=8,n=12); [k.box(.05,.43,.05,'blackGloss',sx*.33,0,-.72+sz*.12,lm=.4) for sx in (-1,1) for sz in (-1,1)]
# ================================================================ restaurant: at the stern, two decks of glass. origin x=-84, y=deck 4
def restaurant():
    k=new(40,12); ox=-84.; HT=6.62; yb=4.2
    protos(k,['chair_velvetGreen','chair_velvetBuff','setting','plant'])
    with k.proto('table4'): round_table(k,.62,.74); vase(k,0,.74,0,h=.13,r=.045,seed=3)
    with k.proto('table2'): round_table(k,.42,.74); vase(k,.0,.74,0,h=.10,r=.035,seed=5)
    xs=np.linspace(-100.6,-68.0,40); w=hb(xs,yb+.3)-.42; st=float(stern(yb+.3))+.30; tz=float(hb(-97.6,yb+.3))-3.2
    out=np.concatenate([np.stack([xs[xs>-97.4]-ox,-w[xs>-97.4]],-1),np.stack([xs[xs>-97.4]-ox,w[xs>-97.4]],-1)[::-1]]); 
    tail=np.array([(st-ox-.3,tz),(st-ox-.3,-tz)]); fl=np.concatenate([out,tail])
    def corner(y,off=.06): t=np.linspace(.04,.98,9)[::-1]; return np.stack([lerp(float(stern(yb+y))+.28,-97.5,t**1.6)-ox-off,lerp(float(hb(stern(yb+y)+3.4,yb+y))-3.45,float(hb(-97.5,yb+y))-.40,1-(1-t)**1.9)+off],-1)
    def cornered(p,y): c=corner(y); n=len(p)-2; return np.concatenate([p[:n],c,p[n:],c[::-1]*(1,-1)])
    k.poly(cornered(fl,0),'parquet',0); wt=hb(xs,yb+HT)-.10; q_=xs>-97.6; k.poly(cornered(np.concatenate([np.stack([xs[q_]-ox,-wt[q_]],-1),np.stack([xs[q_]-ox,wt[q_]],-1)[::-1],[(float(stern(yb+HT))+.2-ox,tz),(float(stern(yb+HT))+.2-ox,-tz)]]),HT),'oak',HT,up=False)
    # inner walls between the windows, following the hull; windows match the outside
    def hz(x,y): return float(hb(x,yb+y))-.40
    wx=np.arange(-94.85,-67,3.35)
    for sg in (-1,1):
        edges=[-97.5]+[q for x in wx for q in (x-1.33,x+1.33)]+[-68.0]
        for i,(a,b) in enumerate(zip(edges[:-1],edges[1:])):
            segs=[(0,HT)] if i%2==0 else [(0,.62),(6.05,HT)]
            for y0,y1 in segs:
                G=np.array([[(x-ox,y,sg*hz(x,y)) for y in np.linspace(y0,y1,4)] for x in np.linspace(a,b,3)]); N=np.zeros_like(G); N[...,2]=-sg; k.grid(G,'wallPanel' if i%2==0 else 'walnut',N=N)
            if i%2==1:
                for x in (a,b): 
                    G=np.array([[(x-ox,y,sg*(hz(x,y)+d)) for d in (0,.36)] for y in (.62,6.05)]); N=np.zeros_like(G); N[...,0]=1 if x==a else -1; k.grid(G,'walnut',.7,N=N)
                G=np.array([[(x-ox,.62,sg*(hz(x,.62)+d)) for d in (-.12,.36)] for x in (a,b)]); N=np.zeros_like(G); N[...,1]=1; k.grid(G,'marble',.8,N=N)
                W_(k,(a+b)/2-ox,3.33,sg*(min(hz(a,3.3),hz(b,3.3))-.02),b-a,5.43,(0,0,-sg))
                for yy in (3.3,): k.rod((a-ox,yy,sg*(hz(a,yy)+.2)),(b-ox,yy,sg*(hz(b,yy)+.2)),.03,'brass',6,.4)
                G=np.array([[(x-ox,y,sg*(hz(x,y)+.30)) for y in (.62,6.05)] for x in (a,b)]); N=np.zeros_like(G); N[...,2]=-sg; k.grid(G,'clear',.05,N=N)
            else:
                x=(a+b)/2; z=hz(x,2.2)
                if i>0 and i<len(edges)-2:
                    k.box(.10,.9,.10,'brass',x-ox,2.2,sg*(z-.07),b=.02,lm=.6); k.lathe([(.055,-.22),(.075,.22)],'shade',x-ox,2.65,sg*(z-.17),seg=14,lm=.2); L_(k,(x-ox,2.95,sg*(z-.2)),9,(.1,.1),(0,1,-sg*.2)); L_(k,(x-ox,2.35,sg*(z-.2)),6,(.1,.1),(0,-1,-sg*.2))
                    for u in (-.30,-.18,.18,.30): k.rod((x-ox+u,.70,sg*(hz(x,.7)-.045)),(x-ox+u,5.9,sg*(hz(x,5.9)-.045)),.022,'brass',8,.5)
    # stern: glass from floor to ceiling
    n=7; W_(k,st-ox+.12,HT/2,0,2*tz,HT,(1,0,0)); sx=lambda y:float(stern(yb+y))+.01; sz=lambda y:float(hb(stern(yb+y)+3.4,yb+y))-3.4
    for i in range(n+1): q=-1+2*i/n; k.rod((sx(0)-ox,0,q*sz(0)),(sx(HT)-ox,HT,q*sz(HT)),.13,'white',10,.6)
    for y in (.18,3.35,HT-.05): k.rod((sx(y)-ox,y,-sz(y)),(sx(y)-ox,y,sz(y)),.115,'white',10,.6)
    k.box(.16,.20,2*sz(0),'white',sx(0)-ox,-.03,0,b=.01,lm=.6)
    k.quad((sx(.1)-ox,.1,tz),(sx(.1)-ox,.1,-tz),(sx(HT)-ox,HT-.05,-tz),(sx(HT)-ox,HT-.05,tz),'clear')
    for sg in (-1,1): # rounded corners
        a=np.linspace(0,1,7); G=np.array([[(lerp(sx(y)+.02,-97.5,t**1.6)-ox,y,sg*lerp(sz(y)-.05,hz(-97.5,y),1-(1-t)**1.9)) for y in np.linspace(0,HT,5)] for t in a]); N=np.zeros_like(G); 
        k.grid(G if sg<0 else G[::-1],'walnut')
    # forward wall: arches of bottles either side of the entrance
    X1=-68.0-ox; zw=hz(-68.0,2)
    k.quad((X1,0,-zw),(X1,0,zw),(X1,HT,zw),(X1,HT,-zw),'wallGreen')
    for zc in (-9.6,-6.1,6.1,9.6):
        with k.at(X1-.02,0,zc,-math.pi/2):
            k.box(2.9,4.6,.34,'walnut',0,0,.0,b=.01,grain='y'); k.quad((-1.3,.5,.175),(1.3,.5,.175),(1.3,4.35,.175),(-1.3,4.35,.175),'black',.5)
            for j in range(9):
                y=.55+j*.42; k.box(2.6,.02,.26,'brass',0,y,.28,lm=.4)
                for i in range(20):
                    if (i*13+j*7)%9: 
                        with k.at(-1.2+i*.126,y+.06,.24,m=rx(math.pi/2)): k.cyl(.038,.26,['ceramicGreen','wine','black'][(i+j)%3],seg=8,lm=.3); k.cyl(.040,.02,'brass',0,.255,0,seg=8,lm=.2)
            L_(k,(0,4.5,.50),46,(2.4,.05),(0,-1,-.12))
    k.box(.10,2.6,3.6,'walnutGloss',X1-.05,0,0,b=.01); [k.box(.05,2.35,.86,'walnutGloss',X1-.12,.02,z,b=.008,lm=.8) for z in (-1.32,-.44,.44,1.32)]; [k.box(.03,.5,.03,'brass',X1-.17,.95,z,b=.008,lm=.4) for z in (-.95,-.80,.80,.95)]
    with k.at(X1-.06,4.0,0,-math.pi/2): frame_art(k,4.2,1.8,seed=0)
    # ceiling: a boat's ribs, with light between them
    for x in np.arange(-96,-69,2.7):
        zz=hz(max(x,-97),HT-.2)-.1; pts=[(x-ox,HT-.06-.55*abs(s)**2.6,s*zz) for s in np.linspace(-1,1,17)]; k.sweep([(-.06,-.11),(.06,-.11),(.06,.11),(-.06,.11)],pts,'walnut',.8)
        for s in (-.62,-.2,.2,.62): spot(k,x-ox+1.35,HT-.004,s*zz,42,1.1) if x<-70 else None
    for x in (-93.0,-84.6,-76.2):
        with k.at(x-ox,0,0): chandelier(k,2.3,46,HT-.75,1.35,w=230); [k.rod((2.2*math.cos(a),HT-.7,2.2*math.sin(a)),(.2*math.cos(a),HT-.05,.2*math.sin(a)),.008,'brass',5,.2) for a in (0,TAU/3,2*TAU/3)]
    # tables
    def table(x,z,n,kind,ch,r0=0):
        with k.at(x,0,z,r0):
            k.inst(kind); R=.62 if n>2 else .42
            for i in range(n):
                a=i*TAU/n; k.inst('chair_'+ch,(R+.30)*math.sin(a),0,(R+.30)*math.cos(a),a+math.pi); k.inst('setting',(R-.19)*math.sin(a),.742,(R-.19)*math.cos(a),a)
    for i,x in enumerate((-95.2,-92.2,-89.2,-86.2,-83.2,-80.2,-77.2,-74.2)):
        for sg in (-1,1): z=hz(x,1)-1.65; table(x-ox,sg*z,2 if i%2 else 2,'table2','velvetBuff',math.pi/2)
    for i,x in enumerate((-92.0,-87.2,-82.4,-77.6)):
        for sg in (-1,1):
            with k.at(x-ox,0,sg*3.35,0 if sg<0 else math.pi): booth(k,i)
            table(x-ox,sg*7.5,4,'table4','velvetGreen',math.pi/4+.1*i); table(x-ox+2.35,sg*(hz(x,1)-4.1),4,'table4','velvetGreen',math.pi/4+.2*i) if i<3 else None
    for sg in (-1,1): table(-73.0-ox,sg*5.6,4,'table4','velvetGreen',.6); table(-72.6-ox,sg*9.6,4,'table4','velvetGreen',.3)
    # carpet to the stern window, with a brass edge
    k.box(28.6,.014,2.3,'carpet',-1.0,.001,0,b=.004,skip='-y'); [k.box(28.6,.018,.03,'brass',-1.0,.001,s*1.17,lm=.3) for s in (-1,1)]
    for z in (-6.6,-3.3,0,3.3,6.6): table(st-ox+1.7,z,2,'table2','velvetBuff',math.pi/2)
    for x,z in ((-96.2,-2.0),(-96.2,2.0),(-69.4,-3.4),(-69.4,3.4),(-69.6,-12.6),(-69.6,12.6)): k.inst('plant',x-ox,0,z,x+z,1.05)
    with k.at(-71.2-ox,0,1.9,-.9): k.box(.9,1.08,.45,'walnutGloss',b=.012); k.box(1.0,.04,.55,'marbleGreen',0,1.08,0,b=.008)
    k.colliders=[dict(r=[-13.6,-1.05,14.9,1.05],y=0)]+[dict(r=[x-.42,-9.9,x+.42,9.9],y=0) for x in (-5.6,-.8,4.0)]+[dict(r=[8.6,-3.4,9.6,3.4],y=0),dict(r=[-13.6,-9.4,-12.7,9.4],y=0)]
    k.extra['meta']=dict(start=dict(x=13.6,z=.9,yaw=1.5,pitch=.05,fov=72),stops=[dict(id='door',name='Entrance',x=13.6,z=.9,yaw=1.5,pitch=.05),dict(id='centre',name='Under the lights',x=3.6,z=.6,yaw=1.45,pitch=.1),dict(id='stern',name='Stern window',x=-13.0,z=1.6,yaw=1.571,pitch=-.07),dict(id='side',name='Window tables',x=-.8,z=8.6,yaw=2.55,pitch=-.05),dict(id='cellar',name='Wine wall',x=9.1,z=-2.6,yaw=-1.25,pitch=.05)],look=[[-15,2.2,0],[0,4.2,0]])
    return k
def booth(k,seed=0):
    """horseshoe seat in channelled velvet round one table; open towards +z"""
    n=30; a=np.linspace(-.18*math.pi,1.18*math.pi,n+1)
    for i in range(n):
        q=(a[i]+a[i+1])/2; r=1.62; w=r*(a[i+1]-a[i])
        with k.at(r*math.cos(q),0,-r*math.sin(q),q+math.pi/2+math.pi): k.cushion(w*1.0,.86,.15,'velvetGreen',0,.34,.0,puff=.35,e=5,n=7,lm=.8)
    for r,h0,h1,m in ((1.72,0,1.24,'walnut'),(1.05,0,.36,'walnut')):
        G=np.array([[(r*math.cos(q),y,-r*math.sin(q)) for y in (h0,h1)] for q in a]); N=np.array([[(math.cos(q)*(1 if r>1.5 else -1),0,-math.sin(q)*(1 if r>1.5 else -1))]*2 for q in a]); k.grid(G,m,.8,N=N)
    G=np.array([[(r*math.cos(q),1.24+.0,-r*math.sin(q)) for r in (1.52,1.74)] for q in a]); N=np.zeros_like(G);N[...,1]=1; k.grid(G,'brass',.5,N=N); G=np.array([[(r*math.cos(q),y,-r*math.sin(q)) for r,y in ((1.0,.36),(1.0,.44),(1.06,.49),(1.4,.49),(1.56,.47))] for q in a]); k.grid(G,'velvetGreen')
    for e in (0,-1): 
        with k.at(1.38*math.cos(a[e]),0,-1.38*math.sin(a[e]),a[e]): k.box(.74,1.26,.07,'walnut',0,0,0,b=.012)
    round_table(k,.62,.74,False); vase(k,0,.74,0,h=.13,r=.045,seed=seed); [k.inst('setting',.43*math.sin(q),.742,.43*math.cos(q),q) for q in (math.pi*.5,math.pi*.75,math.pi,math.pi*1.25,math.pi*1.5)]
# ================================================================ theatre. origin x=41, y=deck 4
def theatre():
    k=new(34,13); X0,X1,Z=-17.,17.,11.6; HT=6.6; XC=22.9
    with k.proto('seat'):
        k.cushion(.50,.13,.50,'velvetRed',0,.36,.02,puff=.45,e=4.5,n=9); 
        with k.at(0,.40,-.24,m=rx(-.18)): k.cushion(.50,.62,.12,'velvetRed',0,0,0,puff=.4,e=4.5,n=11); k.box(.48,.60,.02,'walnut',0,.02,-.07,b=.006,lm=.6)
        for s in (-1,1): k.box(.05,.05,.44,'walnut',s*.275,.60,-.02,b=.012,lm=.6); k.box(.04,.60,.36,'black',s*.275,0,-.05,b=.008,lm=.4)
        k.box(.05,.012,.03,'brass',0,.93,-.335,lm=.3)
    rows=14; rise=.17; r_=lambda i:19.4+1.12*i; yy=lambda i:rise*i
    # stepped floor: one curved step per row
    def arc(r,n=41,m=None): a=math.asin(min(.999,Z/r)) if m is None else m; t=np.linspace(-a,a,n); return np.stack([XC-r*np.cos(t),r*np.sin(t)],-1)
    front=arc(18.8); front=front[front[:,0]<6.38]; k.poly(np.concatenate([[(6.6,Z),(6.6,-Z)],front]) if False else np.concatenate([front,[(6.4,Z),(6.4,-Z)]]),'carpetTheatre',0)
    for i in range(rows):
        a=arc(18.8+1.12*i+ (0 if i==0 else 0)); b=arc(18.8+1.12*(i+1)); y=yy(i); 
        if i: G=np.stack([np.stack([a[:,0],np.full(41,yy(i-1)),a[:,1]],-1),np.stack([a[:,0],np.full(41,y),a[:,1]],-1)],1); N=np.zeros_like(G);N[...,0]=1; k.grid(G,'carpetTheatre',.7,N=N); 
        G=np.stack([np.stack([a[:,0],np.full(41,y),a[:,1]],-1),np.stack([b[:,0],np.full(41,y),b[:,1]],-1)],1); N=np.zeros_like(G);N[...,1]=1; k.grid(G,'carpetTheatre',N=N,uvs=G[...,[2,0]])
        aisle=(.30,) ; r=r_(i); am=math.asin(min(.99,10.7/r)); s=.565/r; n=int(2*am/s)
        for j in range(n+1):
            t=-am+2*am*j/n; z=r*math.sin(t)
            if any(abs(abs(z)-q)<.62 for q in (4.3,)) : continue
            if XC-r*math.cos(t)>3.95: continue   # legroom before the stage
            k.inst('seat',XC-r*math.cos(t),y,z,math.pi/2+t)
        for q in (4.3,): 
            for sg in (-1,1):
                if not i: continue
                R=18.8+1.12*i; t=sg*math.asin(q/R); x=XC-R*math.cos(t)
                with k.at(x,y,R*math.sin(t),math.pi/2+t): k.box(.8,.022,.016,'led',0,-.045,.006,lm=.05)
                L_(k,(x+.12,y-.02,sg*q),.5,(.05,.6),(1,-.6,0))
    yb=yy(rows-1); k.poly(np.concatenate([arc(18.8+1.12*rows)[::-1],[(X0,-Z),(X0,Z)]]) if True else None,'carpetTheatre',yb)
    # walls: tall walnut folds with light behind them
    for sg in (-1,1):
        for xa,xb,m in ((X0,6.6,'wallNight'),(6.6,X1,'black')): q=[(xa,0,sg*Z),(xb,0,sg*Z),(xb,HT,sg*Z),(xa,HT,sg*Z)]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),m)
        for i,x in enumerate(np.arange(X0+1.0,6.0,1.9)):
            with k.at(x,0,sg*(Z-.18),(.30 if sg<0 else math.pi-.30)): k.box(1.55,HT-.7,.06,'walnut',0,.35,0,b=.01,grain='y'); k.box(.03,HT-.8,.02,'led',-.80,.4,-.05,lm=.05)
            L_(k,(x-.85,HT*.5,sg*(Z-.14)),75,(.05,HT-1),(-.7,0,-sg*.5))
        k.box(X1-X0,.35,.12,'walnut',0,0,sg*(Z-.06),b=.01,lm=.6)
    k.quad((X0,0,Z),(X0,0,-Z),(X0,HT,-Z),(X0,HT,Z),'wallNight'); k.quad((X0,HT,-Z),(X1,HT,-Z),(X1,HT,Z),(X0,HT,Z),'black')
    k.box(.10,1.2,9,'black',X0+.06,yb+2.2,0,b=.02) ; k.quad((X0+.12,yb+2.3,-4.3),(X0+.12,yb+2.3,4.3),(X0+.12,yb+3.3,4.3),(X0+.12,yb+3.3,-4.3),'clear') if False else None
    for z in (-7,7): k.box(.08,2.2,1.9,'walnutGloss',X0+.05,yb,z,b=.01); k.box(.05,.16,.6,'led',X0+.1,yb+2.35,z,lm=.05)
    # ceiling waves
    for i,x in enumerate(np.arange(X0+1.6,6,2.3)):
        G=np.array([[(x+d,HT-.45+.28*math.sin(s*3.1+i*.55)+.10*(d/1.0)**2,s*Z/3.14*1.0) for d in (-.95,0,.95)] for s in np.linspace(-3.14,3.14,33)]); N=np.zeros_like(G);N[...,1]=-1; k.grid(G,'walnut',N=N); 
        for s in (-2.2,-1.1,0,1.1,2.2): spot(k,x+1.15,HT-.35,s*Z/3.14,120,1.25)
    # proscenium
    xs=6.4; SW,SH=8.6,5.2
    for sg in (-1,1):
        k.box(.7,HT,Z-SW,'lacquerGreen',xs+.35,0,sg*(Z+SW)/2,b=.02)
        for j in range(5): k.lathe([(.075,0),(.075,SH)],'brass',xs-.02,0,sg*(SW+.12+j*.17),seg=10,a0=math.pi/2,a1=1.5*math.pi,lm=.6)
    k.box(.7,HT-SH,2*Z,'lacquerGreen',xs+.35,SH,0,b=.02); [k.tube([(xs-.02,SH+.10+j*.15,-SW-.1),(xs-.02,SH+.10+j*.15,SW+.1)],.065,'brass',8,.6) for j in range(4)]
    k.box(1.3,.95,2*SW+1.0,'black',xs-.35,0,0,b=.02,lm=.6) if False else None
    k.slab(np.concatenate([[(xs+.3,-SW-.2)],[(xs-1.55*math.cos(t)*.9+.2,-SW*0+ (SW+.2)*math.sin(t)) for t in np.linspace(-1.5,1.5,21)],[(xs+.3,SW+.2)]])[::-1],.0,.92,'parquet','walnut','black',smooth=.5)
    k.poly([(xs+.3,-Z),(X1,-Z),(X1,Z),(xs+.3,Z)],'blackGloss',.92); k.quad((X1,.92,-Z),(X1,.92,Z),(X1,HT,Z),(X1,HT,-Z),'black',.6)
    # house curtain, drawn open, and a swagged border
    for sg in (-1,1):
        k.curtain(2.6,SH-.05+.6,'velvetRed',xs+1.0,.95,sg*(SW-1.0),math.pi/2,folds=10,depth=.34,seed=3+sg,n=170,lm=1.3)
        k.curtain(1.6,SH+.5,'black',xs+3.6,.95,sg*(SW-.4),math.pi/2,folds=10,depth=.2,seed=8+sg); k.curtain(1.6,SH+.5,'black',xs+6.6,.95,sg*(SW-.8),math.pi/2,folds=10,depth=.2,seed=10+sg)
    n=121; zz=np.linspace(-SW,SW,n); G=np.array([[(xs+.85+.10*math.sin(z*12)*(1-.3*v),SH+.55-v*(1.05-.28*abs(math.sin(z*.73))),z) for v in np.linspace(0,1,7)] for z in zz]); k.grid(G,'velvetRed'); k.grid(G[::-1],'velvetRed',.4)
    # the set: a moon, a flight of steps and three rows of waves
    X=xs+8.6
    with k.at(X,3.55,0,-math.pi/2): 
        t=np.linspace(0,TAU,65)[:-1]; k.sweep([(-.06,-.06),(.06,-.06),(.06,.06),(-.06,.06)],np.stack([1.75*np.cos(t),1.75*np.sin(t),0*t],-1),'brass',.4,close=True,up=(0,0,1)); 
        with k.at(m=rx(math.pi/2)): k.disc(1.70,'moon',y=.01,seg=56)
    for q,(dx,h,c) in enumerate(((-1.2,1.5,'ceramicGreen'),(-2.6,1.05,'velvetGreen'),(-4.0,.65,'lacquerGreen'))):
        zz=np.linspace(-SW+.6,SW-.6,81); top=np.array([.92+h+.30*math.sin(z*1.15+q*1.4)+.12*math.sin(z*2.7+q) for z in zz]); G=np.array([[(X+dx,.92,z),(X+dx,t_,z)] for z,t_ in zip(zz,top)]); N=np.zeros_like(G);N[...,0]=-1; k.grid(G,c,N=N); k.tube(np.stack([np.full(81,X+dx),top,zz],-1),.022,'brass',6,.4)
    for i in range(4): k.lathe([(1.7-.36*i,0),(1.7-.36*i,.18)],'white',xs+2.9,.92+.18*i,0,seg=48,lm=.8); k.disc(1.7-.36*i,'white',xs+2.9,.92+.18*(i+1),0,48); k.lathe([(1.71-.36*i,.165),(1.71-.36*i,.18)],'led',xs+2.9,.92+.18*i,0,seg=48,lm=.05)
    k.cyl(.02,1.45,'chrome',xs+2.9,1.64,0,seg=8,lm=.4); k.lathe([(.001,0),(.035,.02),(.032,.10),(.02,.12)],'dark',xs+2.9,3.06,0,seg=12,lm=.4)
    # lighting bars and beams
    for x in (3.2,xs+2.2,xs+5.0):
        k.tube([(x,HT-.55,-9),(x,HT-.55,9)],.03,'dark',8,.3)
        for i,z in enumerate(np.linspace(-7.5,7.5,8)):
            d=unit(V(xs+2.9-x+(.0),-3.4,-z*.55)[None])[0]
            with k.at(x,HT-.75,z): 
                m=np.eye(4); u=-d; a=unit(np.cross(V(0,0,1),u)[None])[0]; m[:3,1]=u; m[:3,0]=a; m[:3,2]=np.cross(a,u)
                with k.at(m=m): k.cyl(.10,.30,'black',seg=12,lm=.4); k.disc(.085,'bulb',y=-.005,seg=12,up=False,lm=.1)
            k.extra['lights'].append(dict(t='SPOT',p=V(x,HT-.8,z),w=620,a=.46,bl=.5,rad=.05,d=d,c=[(1,.72,.45),(.45,.85,.80),(1,.80,.60),(.35,.6,1)][i%4]))
            if x>0:
                Lb=5.6; u=np.cross(d,V(0,1,0)); u/=np.linalg.norm(u); v=np.cross(u,d); t=np.linspace(0,TAU,17); G=np.array([[V(x,HT-.8,z)+d*(s*Lb)+(u*math.cos(q)+v*math.sin(q))*(.07+s*Lb*.19) for s in (0,1)] for q in t]); U=np.array([[(q/TAU,s) for s in (0,1)] for q in t]); 
                with k.on('beams'): k.grid(G,'beam',.01,uvs=U)
    for sg in (-1,1):
        L_(k,(xs+.2,SH+.9,sg*(SW-1.2)),260,(.3,2.2),(.55,-1,0),(1,.70,.45)); L_(k,(3.0,HT-.6,sg*7.6),330,(.4,1.2),(1,-.72,sg*.12),(1,.76,.5)); L_(k,(xs+1.6,1.05,sg*5.6),150,(.2,3.0),(.6,1,0),(.55,.95,.85))
    L_(k,(xs+5.2,1.1,0),220,(.3,9),(1,.75,0),(.50,.90,.85)); L_(k,(-1.5,HT-.7,0),420,(.5,8),(1,-.62,0),(1,.78,.54))
    k.colliders=[dict(r=[3.3,-6.3,4.75,6.3],y=0),dict(r=[-16.4,-9.8,-11.7,9.8],y=yb)]+[dict(r=[-11.9,sg*4.3-.42,3.5,sg*4.3+.42],y=yb,y1=0,ax='x') for sg in (-1,1)]
    k.extra['meta']=dict(start=dict(x=-11.9,z=4.3,yaw=-1.40,pitch=-.03,fov=70),stops=[dict(id='back',name='Last row',x=-12.6,z=-1.2,yaw=-1.60,pitch=-.03),dict(id='aisle',name='Middle aisle',x=-5.4,z=4.3,yaw=-1.37,pitch=-.01),dict(id='front',name='Front row',x=4.4,z=0,yaw=-1.571,pitch=.13),dict(id='house',name='Look back',x=4.5,z=-2.5,yaw=1.45,pitch=.1)],look=[[9,2.8,0],[-6,3,0]])
    return k
MATS['moon']=dict(c=(1,.9,.7),e=2.2,ec=(1,.86,.62),nobake=1); MATS['beam']=dict(c=(1,1,1),glass=1,nobake=1)
# ================================================================ spa. origin x=48, y=deck 10
def spa():
    k=new(44,14); ox=48.; HT=3.05; X0=33.1-ox; Z=13.95
    protos(k,['plant','plant2','bed'])
    O=side(10,28,D[10]['y'],13.95,57); P=[(X0,-Z)]+[(p[0]-ox-.12,p[1]) for p in O if p[0]>=57-1e-6]+[(X0,Z)]
    # pool follows the curve of the glass
    def off(d,z,s=1): F=float(FRONT(D[10]['y']))-d; a=np.linspace(0,math.pi/2,16); e=2.55; x=57+(F-57)*np.sin(a)**(2/e); w=z*np.cos(a)**(2/e); q=[(u-ox,-v) for u,v in zip(x,w)]; return q+[(a_,-b) for a_,b in q[::-1][1:]]
    A=off(2.2,9.4); pool=A+[(3.6,9.4),(3.6,-9.4)] ; A2=off(2.75,8.85); hole=A2+[(4.15,8.85),(4.15,-8.85)]
    k.poly(P,'travertine',0,[pool]); k.poly(P,'ceil',HT,up=False)
    yw=.62; k.slab(pool,0,yw,'marble','travertine','black',[hole],smooth=.4); k.poly(hole,'tile',.06); k.wall(hole,.06,yw-.04,'tile',True,out=False,smooth=.4); 
    with k.on('water'): k.poly(hole,'water',yw-.075,lm=.05)
    for z in (-7,-3.5,0,3.5,7): L_(k,(4.5,.35,z),26,(.1,.1),(1,0,0),(.7,1,.95)); k.cyl(.07,.01,'bulb',4.17,.30,z,m=rz(-math.pi/2),seg=12,lm=.05)
    for i in range(3): k.box(.34,.205*(i+1),2.6,'travertine',3.6-.17-.34*(2-i),0,-5.6,b=.012); 
    k.tube([(2.7,.0,-4.2),(2.7,.95,-4.2),(4.3,1.35,-4.2),(4.3,.62,-4.2)],.022,'brass',10,.5)
    # glass front
    B1=[(p[0],p[1]) for p in P[1:-1]]
    for y0,y1,m in ((0,.20,'travertine'),(2.86,HT,'ceil')): k.wall(B1,y0,y1,m,False,out=False,smooth=.6)
    for i in range(0,len(B1)-1,3):
        p,q=np.array(B1[i]),np.array(B1[min(i+3,len(B1)-1)]); e=q-p; m=(p+q)/2; nn=np.array([-e[1],e[0]])/np.linalg.norm(e); nn=nn if nn@(np.array([-2.,0])-m)>0 else -nn; m=m+nn*.10; W_(k,m[0],1.53,m[1],float(np.linalg.norm(e)),2.7,(nn[0],0,nn[1]))
    for sg in (-1,1): W_(k,(X0+9)/2,1.57,sg*(Z-.08),9-X0,2.5,(0,0,-sg))
    k.wall(B1,.20,2.86,'clear',False,out=False,smooth=.6,lm=.05); seg=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.array(B1),axis=0),axis=1))])
    for t in np.linspace(0,seg[-1],24): x=np.interp(t,seg,[b[0] for b in B1]);z=np.interp(t,seg,[b[1] for b in B1]); k.box(.09,2.7,.09,'white',x,.18,z,b=.015,lm=.5)
    for sg in (-1,1):
        q=[(X0,0,sg*Z),(9,0,sg*Z),(9,.34,sg*Z),(X0,.34,sg*Z)]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),'travertine'); q=[(X0,2.8,sg*Z),(9,2.8,sg*Z),(9,HT,sg*Z),(X0,HT,sg*Z)]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),'ceil')
        q=[(X0,.34,sg*(Z+.02)),(9,.34,sg*(Z+.02)),(9,2.8,sg*(Z+.02)),(X0,2.8,sg*(Z+.02))]; k.quad(*(q if sg<0 else [q[1],q[0],q[3],q[2]]),'clear'); [k.box(.10,2.5,.12,'white',x,.33,sg*(Z-.02),b=.015,lm=.5) for x in np.linspace(X0+.1,9,12)]
    # back wall, sauna and steam
    k.quad((X0,0,Z),(X0,0,-Z),(X0,HT,-Z),(X0,HT,Z),'travertine')
    for i in range(9): z=-4+i; k.box(.06,2.5,.72,'marbleGreen',X0+.04,.2,z*1.02,b=.01) if False else None
    k.box(.5,1.0,5.2,'walnut',X0+1.4,0,0,b=.012); k.box(.62,.05,5.4,'marble',X0+1.4,1.0,0,b=.012); vase(k,X0+1.4,1.05,1.9,h=.36,r=.1,seed=81); [k.box(.34,.06,.24,'bed',X0+1.4,1.05+.065*i,-1.6,b=.02,lm=.6) for i in range(4)]
    for j in range(5):
        for s in range(3):
            k.box(.30,.02,1.0,'walnut',X0+.17,.9+.5*s,-2.2+1.1*j,b=.004,lm=.6); [k.box(.24,.055,.36,['bed','linenGreen'][(j+s)%2],X0+.18,.92+.5*s+.06*i,-2.2+1.1*j+(.2 if i%2 else -.2)*0,b=.018,lm=.5) for i in range(4)]
    L_(k,(X0+.5,2.6,0),70,(.1,5.2),(-.5,-1,0))
    for sg,nm in ((-1,'sauna'),(1,'steam')):
        z0,z1=sorted((sg*6.4,sg*12.6)); xa,xb=X0+.02,X0+4.6; w='oak' if sg<0 else 'tile'
        k.quad((xa+.02,.05,z1),(xb,.05,z1),(xb,.05,z0),(xa+.02,.05,z0),w); k.quad((xa+.02,2.53,z0),(xb,2.53,z0),(xb,2.53,z1),(xa+.02,2.53,z1),w); k.quad((xa+.02,0,z1),(xa+.02,0,z0),(xa+.02,2.55,z0),(xa+.02,2.55,z1),w); k.quad((xa,0,z0+.035),(xb,0,z0+.035),(xb,2.55,z0+.035),(xa,2.55,z0+.035),w); k.quad((xb,0,z1-.035),(xa,0,z1-.035),(xa,2.55,z1-.035),(xb,2.55,z1-.035),w); L_(k,(xa+2.4,2.48,(z0+z1)/2),46,(.8,4.6),(-.2,-1,0),(1,.74,.46) if sg<0 else (.72,1,.94))
        k.box(xb-xa+.1,.5,z1-z0+.2,'travertine',(xa+xb)/2,2.55,(z0+z1)/2,b=.01); [k.box(xb-xa,2.6,.10,'travertine',(xa+xb)/2,0,z,b=.01) for z in (z0-.04,z1+.04)]
        for i,(d,h) in enumerate(((1.7,.45),(1.05,.88))): 
            m='oak' if sg<0 else 'tile'; k.box(d,.05 if sg<0 else h,z1-z0-.1,m,xa+d/2+.02,h-.05 if sg<0 else 0,(z0+z1)/2,b=.008); sg<0 and [k.box(.03,h,z1-z0-.2,'oak',xa+d-.05,0,(z0+z1)/2,lm=.5)]
            L_(k,(xa+d+.05,h-.08,(z0+z1)/2),7,(.03,z1-z0-.4),(.4,-1,0),(1,.62,.32) if sg<0 else (.6,1,.92))
        k.quad((xb,.05,z1-.02),(xb,.05,z0+.02),(xb,2.55,z0+.02),(xb,2.55,z1-.02),'clear'); [k.box(.05,2.5,.05,'bronze',xb,.03,z,b=.006,lm=.5) for z in np.linspace(z0+.03,z1-.03,5)]; k.box(.03,.5,.03,'brass',xb+.05,.95,(z0+z1)/2+.2,b=.008,lm=.4)
        if sg<0: k.box(.6,.55,.6,'dark',xb-.6,.05,z1-.6,b=.02); g=np.random.default_rng(3); [k.cushion(.13,.10,.12,'grey',xb-.8+.12*(i%4)+g.normal(0,.01),.58+.05*(i//12),z1-.8+.13*((i//4)%3),n=5,e=2.4,lm=.5) for i in range(18)]
    # beds facing the bow, stones underfoot, planting
    for i,z in enumerate((-11.4,-9.9,9.9,11.4)): k.inst('bed',5.8 if abs(z)<10.5 else 4.6,0,z,math.pi/2,1.05)
    for i,z in enumerate((-7.4,-2.2,-.6,1.0,2.6,4.2,5.8)): k.inst('bed',.9,0,z,math.pi/2,1.05) if z>-3 else None
    for x,z in ((3.0,8.9),(3.0,-9.0),(X0+5.4,5.6),(X0+5.4,-5.6),(8.4,12.4),(8.4,-12.4)): k.inst('plant',x,0,z,x*z,1.0)
    for x,z in ((-3.4,12.8),(-3.4,-12.8),(-.4,8.0)): k.inst('plant2',x,0,z,x*z,1.0)
    # columns of green tile
    for x,z in ((-4.6,-4.6),(-4.6,4.6),(2.1,-9.9),(2.1,9.9)): k.cyl(.33,HT,'tile',x,0,z,seg=32,cap=False); k.cyl(.40,.14,'bronze',x,0,z,seg=32,b=.02,lm=.5); k.cyl(.40,.10,'bronze',x,HT-.10,z,seg=32,lm=.4)
    # ceiling: slatted waves with light in the folds
    for i in range(15):
        x=-9.6+i*1.48; zz=np.linspace(-1,1,33); zmax=min(12.6,12.6 if x<9 else 12.6*math.sqrt(max(.05,1-((x-9)/9.2)**2))); pts=[(x,HT-.16-.16*math.sin(z*zmax*.42+i*.5),z*zmax) for z in zz]; k.sweep([(-.05,-.075),(.05,-.075),(.05,.075),(-.05,.075)],pts,'oak',.8); [L_(k,(x+.35,HT-.05,z*zmax*.5),16,(.05,zmax*.9),(0,-1,0)) for z in (-1,1)]; [k.quad((x+.62,HT-.012,z0_),(x+.68,HT-.012,z0_),(x+.68,HT-.012,z1_),(x+.62,HT-.012,z1_),'led',.05) for z0_,z1_ in ((-zmax*.9,-.4),(.4,zmax*.9))]
    for x in np.arange(-8.2,15,3.1):
        for z in (-10,-6,-2,2,6,10): (abs(z)<9 or x<9) and spot(k,float(x)+.45,HT-.004,z,60,1.3)
    k.colliders=[dict(r=[-9.2,-5.6,.0,5.6],y=0),dict(r=[-9.0,-12.8,2.2,-10.6],y=0) if False else dict(r=[-9.4,-12.6,-6.4,12.6],y=0),dict(r=[-6.6,-12.4,1.4,-5.4],y=0),dict(r=[-6.6,5.4,1.4,12.4],y=0),dict(r=[2.35,-4.0,3.3,8.4],y=0),dict(r=[-.2,-4.0,2.6,-3.0],y=0),dict(r=[-.2,6.6,2.8,7.6],y=0)]
    k.extra['meta']=dict(start=dict(x=-6.6,z=.6,yaw=-1.52,pitch=-.05,fov=74),stops=[dict(id='welcome',name='By the welcome desk',x=-6.6,z=.6,yaw=-1.52,pitch=-.05),dict(id='pool',name='Pool edge',x=2.8,z=1.8,yaw=-1.571,pitch=-.12),dict(id='beds',name='Warm beds',x=-1.4,z=6.8,yaw=-1.15,pitch=-.08),dict(id='sauna',name='Sauna',x=-6.9,z=-8.6,yaw=1.35,pitch=-.05),dict(id='steam',name='Steam room',x=-6.9,z=8.8,yaw=1.75,pitch=-.05)],look=[[9,1.2,0],[-10,1.4,-9]])
    return k
# ================================================================ pool deck. origin x=-9.5, y=deck 10. The ship itself is the background
def pool():
    k=new(30,15); ox=-9.5; protos(k,['bed','stool','chair_cushion','plant'])
    import ship as SH
    for n,H_,sd in (('palmA',4.6,1),('palmB',3.8,5)):
        with k.proto(n): SH.palm(k,H_,sd,18)
    with k.proto('parasol'): SH.parasol(k)
    px0,px1,pz=-22.0-ox,3.0-ox,4.3; r=1.6; t=np.linspace(0,math.pi/2,9); rr=lambda g:[(cx+(r+g)*math.cos(a0+a),cz+(r+g)*math.sin(a0+a)) for cx,cz,a0 in ((px0+r,-pz+r,math.pi),(px1-r,-pz+r,1.5*math.pi),(px1-r,pz-r,0),(px0+r,pz-r,.5*math.pi)) for a in t]
    X0,X1,Z=-33.8-ox,19.7-ox,14.55; wp=[(8.6-ox,-2.6),(8.6-ox,2.6)]
    k.poly([(X0,-Z),(X1,-Z),(X1,Z),(X0,Z)],'teak',.014,[rr(1.12)]+[ring(2.32,40,cx=c[0],cz=c[1]) for c in wp])
    h=.46; k.slab(rr(1.1),0,h-.05,'white','tileWhite','white',[rr(0)],.9); k.slab(rr(1.15),h-.05,h,'teak','teak','teak',[rr(-.02)],.9); k.poly(rr(.02),'tile',-1.0,lm=1); k.wall(rr(.0),-1.0,h-.05,'tile',True,out=False,smooth=.4)
    with k.on('water'): k.poly(rr(.0),'water',h-.13,lm=.05)
    for x in np.arange(px0+2.5,px1,4.5):
        for sg in (-1,1): k.disc(.0,'bulb') if False else None; L_(k,(x,-.35,sg*(pz-.1)),60,(.2,.2),(0,0,-sg),(.72,1,.96)); 
    for z in (-1.2,1.2): k.tube([(px1+.7,h,z),(px1+.7,h+.75,z),(px1-.35,h+.75,z),(px1-.35,-.2,z)],.022,'steel',10,.5)
    for i in range(4): k.box(.32,.25*(4-i)-.02,2.0,'tileWhite',px1-.2-.32*i,-1.0,0,lm=.6)
    for c in wp:
        k.lathe([(2.32,0),(2.32,.50),(2.24,.56),(1.55,.56),(1.55,-.2),(.9,-.2),(.9,-.5),(.01,-.5)],'tileWhite',c[0],0,c[1],seg=44,sharp=(1,3,4,5,6)); k.lathe([(1.90,.561),(1.60,.575),(1.56,.56)],'marble',c[0],0,c[1],seg=44,lm=.4)
        with k.on('water'): k.disc(1.55,'water',c[0],.46,c[1],44,.05)
        L_(k,(c[0],-.2,c[1]),40,(.5,.5),(0,1,0),(.72,1,.96))
    # sun beds and shade
    for sg in (-1,1):
        for i,x in enumerate(np.arange(px0+.6,px1-.2,1.12)):
            if i%6==5: k.inst('parasol',x,.014,sg*7.0,0,1.0); continue
            k.inst('bed',x,.014,sg*7.0,math.pi if sg>0 else 0)
        for x in (-25.6-ox,5.4-ox): k.inst('palmA' if sg>0 else 'palmB',x,.014,sg*6.2,sg+x,1.0)
        # under the gallery: day beds between white curtains
        for i,x in enumerate(np.arange(-27-ox,12-ox,6.4)):
            with k.at(float(x),.014,sg*12.0,math.pi if sg>0 else 0):
                k.box(2.5,.16,1.75,'teak',0,.10,0,b=.012); k.cushion(2.4,.20,1.65,'cushion',0,.26,0,puff=.2,e=10,n=16); [k.pillow(.56,.18,.50,m,xx,.44,-.58,m=rx(1.0),seed=40+i+j,lm=.8) for j,(xx,m) in enumerate(((-.78,'linenGreen'),(-.24,'bed'),(.30,'linenBuff'),(.84,'bed')))]
                for xx in (-1.42,1.42): k.box(.09,2.75,.09,'white',xx,0,-.95,b=.01); k.box(.09,2.75,.09,'white',xx,0,.95,b=.01); k.curtain(.42,2.6,'canvas',xx,.05,-.72,math.pi/2,folds=4,depth=.10,seed=i,lm=.6)
                k.box(2.95,.09,2.05,'white',0,2.72,0,b=.012,lm=.7)
            if i<6: 
                with k.at(float(x)+3.2,.014,sg*12.2): k.cyl(.34,.03,'teak',0,.66,0,seg=20,b=.006,lm=.7); k.cyl(.025,.66,'dark',seg=8,lm=.3); k.cyl(.2,.02,'dark',seg=14,lm=.3); [k.inst('chair_cushion',s*.72,0,0,-s*math.pi/2) for s in (-1,1)]
        # posts that carry the gallery
        for x in np.arange(-29.2-ox,13.5-ox,6.0): k.cyl(.13,3.32,'white',float(x),0,sg*8.95,seg=20,cap=False); k.cyl(.19,.10,'steel',float(x),0,sg*8.95,seg=20,b=.02,lm=.5)
        for x in np.arange(-28-ox,14-ox,3.0): spot(k,float(x),3.30,sg*11.0,34,1.3)
    # slatted ceiling under the gallery
    for sg in (-1,1):
        for z in np.arange(9.4,14.4,.24): k.box(46.5,.05,.09,'oak',-7.8-ox,3.22,sg*float(z),lm=.45,skip='+y')
    # the bar at the forward end
    with k.at(16.7-ox,.014,0,-math.pi/2): bar(k,9.4,front='tile',top='marble',stools=9,back=True); k.box(10.6,.14,3.6,'white',0,2.86,-.5,b=.03); k.quad((-5.2,2.855,1.2),(-5.2,2.855,-2.2),(5.2,2.855,-2.2),(5.2,2.855,1.2),'oak'); [k.cyl(.07,2.86,'white',s*5.1,0,1.1,seg=14,cap=False) for s in (-1,1)]; [spot(k,float(x),2.85,.3,26,1.2) for x in np.linspace(-4,4,6)]
    for z in (-7.6,7.6): k.inst('plant',17.6-ox,.014,z,z,1.1)
    # aft end: towels and a small stage
    with k.at(-31.2-ox,.014,0,math.pi/2): k.box(3.2,1.9,.7,'teak',0,0,0,b=.012); [k.box(.9,.02,.5,'teak',-1.0+1.0*i,.5+.45*j,.12,lm=.6) for i in range(3) for j in range(3)]; [k.box(.7,.055,.36,['bed','linenGreen'][(i+j)%2],-1.0+1.0*i,.53+.45*j+.058*q,.17,b=.02,lm=.5) for i in range(3) for j in range(3) for q in range(4)]; k.box(3.3,.05,.82,'white',0,1.9,0,b=.012)
    k.colliders=[dict(r=[X0+.6,-14.1,X1-.4,-13.2],y=.014),dict(r=[X0+.6,13.2,X1-.4,14.1],y=.014),dict(r=[px0-1.4,-10.6,X1-1.0,-8.5],y=.014),dict(r=[px0-1.4,8.5,X1-1.0,10.6],y=.014),dict(r=[X0+3.4,-13.6,px0-1.45,13.6],y=.014),dict(r=[px1+1.35,-10.6,px1+2.6,10.6],y=.014),dict(r=[20.6,-10.6,24.6,10.6],y=.014),dict(r=[25.6,-14.0,28.6,-6.6],y=.014),dict(r=[25.6,6.6,28.6,14.0],y=.014),dict(r=[px0-1.4,-5.95,px1+2.6,-5.52],y=.014),dict(r=[px0-1.4,5.52,px1+2.6,5.95],y=.014)]
    k.extra['meta']=dict(start=dict(x=23.2,z=5.6,yaw=1.33,pitch=-.06,fov=72),stops=[dict(id='bar',name='Pool bar',x=22.6,z=-1.0,yaw=-1.45,pitch=-.03),dict(id='pool',name='Pool',x=13.9,z=5.7,yaw=1.38,pitch=-.12),dict(id='shade',name='In the shade',x=-2.0,z=9.6,yaw=-2.3,pitch=-.04),dict(id='rail',name='At the rail',x=5.1,z=12.5,yaw=3.05,pitch=-.05),dict(id='aft',name='Towards the funnel',x=1.0,z=-8.9,yaw=1.25,pitch=.16)],look=[[0,1,0],[25,1.4,0]])
    return k
ROOMS=dict(atrium=atrium,restaurant=restaurant,theatre=theatre,spa=spa,pool=pool)
VIEW=dict(atrium=[((6.6,1.6,3.4),(-1,3.6,-.6),84),((-.6,5.0,7.0),(0,3.2,0),84)],restaurant=[((13.6,1.6,.9),(-14,2.6,0),80),((-6,1.6,3.8),(-14,2.2,-3),80)],theatre=[((-14.4,3.7,4.3),(8,2.4,-.5),80),((3.4,1.7,-3),(-10,3.0,1),84)],spa=[((-6.8,1.6,2.9),(9,1.1,-1),84),((2.9,1.6,5.0),(-9,1.2,-7),84)],pool=[((23.2,1.65,5.6),(0,1.2,-1),80),((-2,1.65,9.7),(8,1.2,2),80)])
if __name__=='__main__':
    mode,which=sys.argv[1],sys.argv[2].split(',')
    for n in which:
        k=ROOMS[n](); print(n,'tris',k.tris(),'patches',len(k.P),{a:len(b) for a,b in k.insts.items()},'lights',len(k.extra['lights']),flush=True)
        if n=='pool' or mode=='bake' and n=='pool':
            import ship as SH
            ctx=[p for p in SH.k.P if p['node'] in ('d11','d12','d10')]; ctx=[dict(p,P=p['P']-V(-9.5,D[10]['y'],0),node='ctx') for p in ctx]
        else: ctx=[]
        if mode=='preview':
            M2=dict(MATS); M2['mirror']=dict(c=(.8,.8,.8),r=.02,m=1); M2['water']=dict(c=(.02,.16,.16),r=.03); M2['beam']=dict(c=(1,1,1),glass=1); M2['screen']=dict(c=(.01,.01,.01),r=.1)
            for i,(c,l,f) in enumerate(VIEW[n]): bake.preview(f'/tmp/r-{n}{i}.jpg',[p for p in k.P if p['node']!='beams']+bake.expand(k,False)+ctx,M2,c,l,f,(1120,630),int(sys.argv[3]) if len(sys.argv)>3 else 16,k.extra['lights'],sky=1.4,exposure=float(sys.argv[4]) if len(sys.argv)>4 else 0,sun=(.4,.5,.6,3) if n=='pool' else None)
        else: 
            for p in ctx: p['node']='ctx'
            bake.finish(k,n,MATS,OUT,size=2048,psize=2048 if n in('restaurant','theatre') else 1024,spp=int(sys.argv[3]) if len(sys.argv)>3 else 48,density=90,sea=(.20,.24,.26),ctx=ctx)
