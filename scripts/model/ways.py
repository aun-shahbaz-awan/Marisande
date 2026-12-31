"""The ways between places: cabin corridors, the lift and stair hall, the lift itself, the doors, and the
long gallery beside the sea. Everything is made as short pieces that the site repeats."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *; from furn import *; from mats import M as MATS
from venues import new,W_,L_,spot,balustrade,protos
import bake
lerp=lambda a,b,t:a+(b-a)*t
OUT=os.environ.get('OUT') or os.path.join(os.path.dirname(__file__),'../../public/m'); W=3.7; CW=1.3; CH=2.35; LH=2.5; RISE=2.9; GW=4.2; GH=2.75
def Q(k,a,b,c,d,m,lm=None): k.quad(a,b,c,d,m,lm)
def wallz(k,x0,x1,y0,y1,z,s,mat,ops=(),lm=None):
    """a wall in a plane of constant z, facing s, with openings (x0,x1,y0,y1)"""
    xs=sorted({x0,x1,*[o[0] for o in ops],*[o[1] for o in ops]})
    for a,b in zip(xs[:-1],xs[1:]):
        m=(a+b)/2; h=[o for o in ops if o[0]<=m<=o[1]]
        for c,d in ([(y0,y1)] if not h else [(y0,max(y0,min(y1,h[0][2]))),(max(y0,min(y1,h[0][3])),y1)]):
            if d-c<.004: continue
            q=[(a,c,z),(b,c,z),(b,d,z),(a,d,z)]; k.quad(*(q if s>0 else [q[1],q[0],q[3],q[2]]),mat,lm)
def rail(k,x0,x1,z,s,y=.92):
    """handrail along a wall whose face looks towards s"""
    k.rod((x0,y,z+s*.055),(x1,y,z+s*.055),.019,'walnut',10,.7)
    for x in np.arange(x0+.12,x1,.95): k.rod((x,y-.012,z+s*.045),(x,y-.05,z),.008,'brass',6,.2)
def side(k,z,s,door=None,w=.76,art=None,mirror=False):
    """one module of corridor wall. s: the way it faces. door: centre of the door opening"""
    ops=[(door-w/2,door+w/2,0,2.05)] if door is not None else []; h=W/2
    wallz(k,-h,h,.10,.90,z,s,'wallPanel',ops); wallz(k,-h,h,.94,CH,z,s,'wall',ops); 
    segs=[(-h,h)] if door is None else [(-h,door-w/2-.07),(door+w/2+.07,h)]
    for a,b in segs: 
        if b-a>.05: k.box(b-a,.10,.022,'walnut',(a+b)/2,0,z+s*.008,b=.004,lm=.6); k.box(b-a,.045,.018,'walnut',(a+b)/2,.898,z+s*.006,b=.004,lm=.6)
    k.box(.07,CH,.05,'walnut',-h,0,z+s*.012,b=.008,grain='y',lm=.7)
    big=max(segs,key=lambda q:q[1]-q[0]); 
    if door is not None:
        for x in (-w/2-.035,w/2+.035): k.box(.07,2.05,.05,'lacquerGreen',door+x,0,z+s*.012,b=.006,lm=.7,skip='+y')
        k.box(w+.14,.07,.05,'lacquerGreen',door,2.05,z+s*.012,b=.006,lm=.7); 
        for x in (-w/2+.004,w/2-.004): q=[(door+x,0,z),(door+x,0,z-s*.06),(door+x,2.05,z-s*.06),(door+x,2.05,z)]; k.quad(*q,'lacquerGreen',.6)
        k.quad((door-w/2,2.036,z),(door+w/2,2.036,z),(door+w/2,2.036,z-s*.06),(door-w/2,2.036,z-s*.06),'lacquerGreen',.5); k.quad((door-w/2,.003,z),(door+w/2,.003,z),(door+w/2,.003,z-s*.06),(door-w/2,.003,z-s*.06),'brass',.5)
        sd=1 if abs(big[0]-(door+w/2+.07))<.01 else -1; px=door+sd*(w/2+.26) if abs(door)<1 else door-(w/2+.26)
        k.box(.24,.15,.014,'lacquerGreen',px,1.46,z+s*.007,b=.004,lm=.9); k.box(.20,.018,.05,'brass',px,1.665,z+s*.02,b=.004,lm=.4); k.quad(*((px-.09,1.662,z+s*.04),(px+.09,1.662,z+s*.04),(px+.09,1.662,z+s*.012),(px-.09,1.662,z+s*.012)),'led',.05); L_(k,(px,1.64,z+s*.05),1.1,(.16,.03),(0,-1,s*.35))
        rail(k,big[0]+.12,(px-.24 if px<big[1] and px>big[0] and px>sum(big)/2 else big[1]-.12),z,s) if big[1]-big[0]>1 else None
    else: rail(k,-h+.12,h-.12,z,s)
    if art:
        with k.at(0,1.58,z+s*.004,0 if s>0 else math.pi): frame_art(k,*art)
        k.tube([(-.32,2.12,z+s*.10),(.32,2.12,z+s*.10)],.014,'brass',8,.4); k.rod((0,2.12,z+s*.10),(0,2.16,z),.007,'brass',6,.2); L_(k,(0,2.10,z+s*.11),5,(.6,.03),(0,-1,-s*.55))
def tube(k):
    h=W/2; k.quad((-h,0,CW),(h,0,CW),(h,0,0),(-h,0,0),'carpet'); k.quad((-h,CH,0),(h,CH,0),(h,CH,CW),(-h,CH,CW),'ceil')
    for z in (.0,CW): s=1 if z==0 else -1; k.box(W,.07,.06,'ceil',0,CH-.07,z+s*.03,b=.012,lm=.7)
    for x in (-h,): k.box(.07,.05,CW,'walnut',x,CH-.05,CW/2,b=.008,lm=.6)
    spot(k,0,CH-.003,CW/2,13,1.8)
def cap(k):
    """closes the end of a corridor; faces +x"""
    k.quad((0,.10,CW/2),(0,.10,-CW/2),(0,CH,-CW/2),(0,CH,CW/2),'wallGreen'); k.box(.024,.10,CW,'walnut',.012,0,0,b=.004,lm=.6)
    with k.at(.012,1.52,0,math.pi/2): frame_art(k,.80,1.0,seed=4)
    k.box(.30,.05,.92,'walnut',.16,.74,0,b=.008); [k.box(.24,.74,.04,'walnut',.15,0,z,b=.006,grain='y',lm=.7) for z in (-.38,.38)]; vase(k,.17,.79,.0,h=.24,r=.07,seed=61); books(k,.16,.79,.30,2,5,.2); L_(k,(.22,CH-.1,0),9,(.05,.7),(-.5,-1,0))
def leaf(k,w=.76,h=2.028):
    """a cabin door, seen from the corridor (-z) and from the cabin (+z); origin at the middle of its foot"""
    k.box(w-.014,h,.042,'walnut',0,.004,0,b=.004,grain='y'); 
    for s in (-1,1):
        for y0,y1 in ((.14,.92),(1.06,1.90)):
            for x in (-w/2+.10,w/2-.13): k.box(.010,y1-y0,.007,'brass',x,y0,s*.0225,lm=.25)
            for y in (y0,y1): k.box(w-.23,.010,.007,'brass',-.015,y-.005,s*.0225,lm=.25)
        with k.at(w/2-.07,1.0,s*.021): k.box(.045,.18,.008,'brass',0,-.09,s*.004,b=.003,lm=.5); k.tube([(0,0,0),(0,0,s*.045),(-.11,0,s*.05)],.009,'brass',8,.5,cap=True)
    k.box(.05,.075,.012,'black',w/2-.07,1.16,-.026,b=.004,lm=.4); k.quad((-.016,1.52,.024),(.016,1.52,.024),(.016,1.552,.024),(-.016,1.552,.024),'black',.2)
def vleaf(k,w=.89,h=2.28):
    """one half of the double doors of a public room"""
    f=.13; k.box(f,h,.05,'walnutGloss',-w/2+f/2,.006,0,b=.005,grain='y'); k.box(f,h,.05,'walnutGloss',w/2-f/2,.006,0,b=.005,grain='y'); k.box(w-2*f,.30,.05,'walnutGloss',0,.006,0,b=.004); k.box(w-2*f,.13,.05,'walnutGloss',0,h-.124,0,b=.004)
    q=[(-w/2+f,.30,0),(w/2-f,.30,0),(w/2-f,h-.12,0),(-w/2+f,h-.12,0)]; q=[(a,b,.016) for a,b,_ in q]; k.quad(*q,'lacquerGreen'); q=[(a,b,-.016) for a,b,_ in q]; k.quad(q[1],q[0],q[3],q[2],'lacquerGreen')
    for s in (-1,1): 
        for x in (-w/2+f+.02,w/2-f-.02): k.box(.012,h-.46,.03,'brass',x,.32,s*.012,lm=.3)
        k.rod((w/2-.065,.80,s*.075),(w/2-.065,1.55,s*.075),.014,'brass',10,.6); [k.rod((w/2-.065,y,s*.075),(w/2-.065,y,s*.02),.009,'brass',6,.2) for y in (.86,1.49)]
def lleaf(k,w=.60,h=2.10): 
    k.box(w-.004,h-.006,.03,'bronze',0,.004,0,b=.003); [k.box(.012,h-.16,.006,'brass',x,.08,s*.017,lm=.3) for x in (-.17,0,.17) for s in (-1,1)]
def car(k):
    """inside the lift. doors at z=0, visitor looks along +z when stepping in"""
    X,Z,H=.95,1.75,2.4; k.quad((-X,0,Z),(X,0,Z),(X,0,-.12),(-X,0,-.12),'marbleGreen'); k.quad((-X,H,-.12),(X,H,-.12),(X,H,Z),(-X,H,Z),'lacquer'); 
    for s in (-1,1):
        q=[(s*X,0,-.0),(s*X,0,Z),(s*X,H,Z),(s*X,H,-.0)]; k.quad(*(q if s<0 else [q[1],q[0],q[3],q[2]]),'walnutGloss'); [k.box(.012,H-.2,.014,'brass',s*(X-.004),.1,z,lm=.3) for z in (.05,.60,1.15,1.70)]; k.rod((s*(X-.055),.92,.25),(s*(X-.055),.92,Z-.12),.017,'brass',10,.6)
        wx=[(-X,-.60),(.60,X)][s>0]; k.quad((wx[1],0,0),(wx[0],0,0),(wx[0],H,0),(wx[1],H,0),'bronze'); 
    k.quad((.60,2.10,0),(-.60,2.10,0),(-.60,H,0),(.60,H,0),'bronze'); k.quad((-X,0,Z),(X,0,Z),(X,.95,Z),(-X,.95,Z),'walnutGloss'); k.quad((-X+.06,1.02,Z-.012),(X-.06,1.02,Z-.012),(X-.06,2.22,Z-.012),(-X+.06,2.22,Z-.012),'mirror'); k.box(2*X,.06,.03,'brass',0,.955,Z-.015,b=.004,lm=.5); k.box(2*X,.18,.02,'walnutGloss',0,2.22,Z-.01,lm=.6); k.rod((-X+.12,.90,Z-.07),(X-.12,.90,Z-.07),.017,'brass',10,.6)
    k.box(.02,.62,.26,'brass',X-.010,.92,.33,b=.006,lm=1.2); k.box(.05,.10,.52,'black',0,2.2,.0) if False else None
    for a,b,c,d in ((-.72,.18,.72,.22),(-.72,1.50,.72,1.54),(-.74,.18,-.70,1.54),(.70,.18,.74,1.54)): k.quad((a,H-.004,d),(a,H-.004,b),(c,H-.004,b),(c,H-.004,d),'led',.05)
    L_(k,(0,H-.03,.86),34,(1.4,1.3)); k.disc(.32,'brass',0,.003,.86,28,.6,r2=.29); 
WX0,WX1,WZ=-5.40,-1.70,1.45
def flightA(): return [(-1.7-.28*i,-1.7-.28*(i+1),RISE/17*(i+1)) for i in range(8)]
def flightB(): return [(-3.94+.32*i,-3.94+.32*(i+1),RISE/17*(10+i)) for i in range(7)]
def lobby(k):
    """three lifts on the forward side, an open stair on the aft side, corridors to left and right"""
    X,Z=5.55,5.1; k.poly([(-X,-Z),(X,-Z),(X,Z),(-X,Z)],'terrazzo',0,[[(WX0,-WZ),(WX1,-WZ),(WX1,WZ),(WX0,WZ)]]); k.poly([(-X,-Z),(X,-Z),(X,Z),(-X,Z)],'ceil',LH,[[(WX0,-WZ),(WX1,-WZ),(WX1,WZ),(WX0,WZ)]],up=False)
    # the thickness of the floor above, seen in the stairwell
    for a,b in (((WX0,WZ),(WX1,WZ)),((WX1,WZ),(WX1,-WZ)),((WX1,-WZ),(WX0,-WZ))): k.quad((a[0],LH,a[1]),(b[0],LH,b[1]),(b[0],RISE,b[1]),(a[0],RISE,a[1]),'walnut')
    # walls fore and aft
    for x,s in ((X-.02,-1),(-X+.02,1)):
        ops=[(z-.60,z+.60) for z in (-2.7,0,2.7)] if s<0 else []; e=sorted({-Z,Z,*[q for o in ops for q in o]})
        for a,b in zip(e[:-1],e[1:]):
            hole=any(o[0]<=(a+b)/2<=o[1] for o in ops)
            for c,d,m in (((0,LH,'wallPanel'),) if s>0 else ((2.10,LH,'marble'),) if hole else ((0,LH,'marble'),)): k.quad((x,c,b),(x,c,a),(x,d,a),(x,d,b),m)
        k.box(.03,.11,2*Z,'walnut',x+s*.015,0,0,b=.005,lm=.6) if s>0 else None
        k.box(.05,.09,2*Z,'walnut',x+s*.025,LH-.09,0,b=.008,lm=.6)
    k.quad((WX0-.005,LH,WZ),(WX0-.005,LH,-WZ),(WX0-.005,RISE,-WZ),(WX0-.005,RISE,WZ),'wallPanel')
    for z in (-2.7,0,2.7): # lift fronts
        x=X-.02; [k.box(.05,2.10,.12,'brass',x-.02,0,z+q,b=.006,lm=.7,skip='+y') for q in (-.66,.66)]; k.box(.05,.12,1.44,'brass',x-.02,2.10,z,b=.006,lm=.7); [k.quad((x,0,z+q),(x+.10,0,z+q),(x+.10,2.1,z+q),(x,2.1,z+q),'bronze',.5) for q in (-.6,.6)]; k.quad((x,2.1,z-.6),(x,2.1,z+.6),(x+.10,2.1,z+.6),(x+.10,2.1,z-.6),'bronze',.5); k.quad((x,.002,z-.6),(x,.002,z+.6),(x+.12,.002,z+.6),(x+.12,.002,z-.6),'brass',.5)
        k.box(.02,.13,.34,'black',x-.045,2.255,z,b=.004,lm=.5)
    for z in (-1.35,1.35): k.box(.015,.22,.10,'brass',X-.03,1.06,z,b=.004,lm=.7); [k.disc(.0,'bulb') if False else k.box(.008,.022,.022,'led',X-.040,1.12+q,z,lm=.1) for q in (0,.07)]; k.lathe([(.05,.0),(.07,.12),(.055,.26)],'shade',X-.14,1.62,z,seg=18,lm=.4); k.rod((X-.03,1.70,z),(X-.14,1.66,z),.008,'brass',6,.2); k.extra['lights'].append(dict(t='POINT',p=(k.M[-1]@np.array([X-.14,1.76,z,1.]))[:3],w=9,rad=.05,c=(1,.76,.48)))
    # frames to the corridors
    for sg in (-1,1):
        k.box(2*X,LH-CH,.09,'walnut',0,CH,sg*(Z-.045),b=.008,lm=.7); [k.box(.34,CH,.16,'walnut',x,0,sg*(Z-.08),b=.012,grain='y') for x in (-X+.17,X-.17)]; [k.box(.13,CH,.13,'walnut',x,0,sg*(Z-.065),b=.012,grain='y') for x in (-1.75,1.75)]; [k.box(.15,.10,.15,'brass',x,0,sg*(Z-.065),b=.01,lm=.4) for x in (-1.75,1.75)]
def stair(k):
    """two flights and a landing, up to the deck above"""
    for A,z0,z1,first in ((flightA(),.10,1.38,0),(flightB(),-1.38,-.10,RISE/17*9)):
        prev=first
        for a,b,y in A: 
            k.quad((a,prev,z0),(a,prev,z1),(a,y,z1),(a,y,z0),'marble',.8); k.quad((min(a,b),y,z1),(max(a,b),y,z1),(max(a,b),y,z0),(min(a,b),y,z0),'marble'); d=1 if b>a else -1; k.quad((a+d*.045,y+.006,z1-.17),(b,y+.006,z1-.17),(b,y+.006,z0+.17),(a+d*.045,y+.006,z0+.17),'carpet',.8); k.box(.03,.008,z1-z0-.3,'brass',a+d*.02,y,(z0+z1)/2,lm=.3); prev=y
        end=A[-1][1]; top=prev+RISE/17; e_=end-(.012 if first else -.004); k.quad((e_,prev,z0),(e_,prev,z1),(e_,top,z1),(e_,top,z0),'marble',.8)
        for z in (z0,z1): # stringers, glass, rail
            x0,x1=A[0][0],end; n=2; G=np.array([[(lerp(x0,x1,t),lerp(first,top,t)-.26+h,z) for h in (0,.34)] for t in (0,1)]); k.grid(G,'walnut',.8); k.grid(G[::-1],'walnut',.8)
            q=[(x0,first+.14,z),(x1,top+.14,z),(x1,top+.98,z),(x0,first+.98,z)]; k.quad(*q,'clear'); k.quad(q[1],q[0],q[3],q[2],'clear'); k.tube([(x0+.0,first+1.0,z),(x1,top+1.0,z)],.022,'brass',10,.6)
        G=np.array([[(lerp(A[0][0],end,t),lerp(first,top,t)-.26,z) for z in (z0,z1)] for t in (0,1)]); k.grid(G,'walnut',.7)
    yl=RISE/17*9; k.quad((WX0,yl,1.38),(-3.94,yl,1.38),(-3.94,yl,-1.38),(WX0,yl,-1.38),'marble'); k.quad((WX0,yl-.22,-1.38),(-3.94,yl-.22,-1.38),(-3.94,yl-.22,1.38),(WX0,yl-.22,1.38),'walnut',.7); [k.quad((WX0,yl-.22,z),(-3.94,yl-.22,z),(-3.94,yl,z),(WX0,yl,z),'walnut',.6) for z in (-1.38,1.38)]; k.quad((-3.94,yl-.22,-.10),(-3.94,yl-.22,.10),(-3.94,yl,.10),(-3.94,yl,-.10),'walnut',.5)
    for z in (-1.38,1.38): q=[(WX0,yl+.05,z),(-3.94,yl+.05,z),(-3.94,yl+.98,z),(WX0,yl+.98,z)]; k.quad(*q,'clear'); k.quad(q[1],q[0],q[3],q[2],'clear'); k.tube([(WX0,yl+1.0,z),(-3.94,yl+1.0,z)],.022,'brass',10,.6)
    k.box(.07,1.14,.07,'brass',WX1+.02,0,0,b=.008,lm=.5)
    L_(k,(-4.6,yl-.26,0),9,(.8,1.6))
def lobby2(k):
    X,Z=5.55,5.1
    for z in (-WZ-.03,WZ+.03): balustrade(k,[(WX1,z),(WX0,z)],0); k.box(.07,1.14,.07,'brass',WX1+.02,0,z,b=.008,lm=.5)
    with k.at(-X+.03,2.0,0,math.pi/2): frame_art(k,2.0,1.1,seed=2)
    # somewhere to sit, something green, the deck compass
    for sg in (-1,1):
        with k.at(-X+.50,0,sg*3.25,math.pi/2): sofa(k,1.9,.80,'velvetGreen' if sg>0 else 'velvetRust',cush=('linenBuff','boucle'),seed=3+sg)
        with k.at(-X+.03,1.62,sg*3.25,math.pi/2): frame_art(k,1.5,.8,seed=3 if sg>0 else 5)
        with k.at(-X+1.75,0,sg*3.25): coffee(k,.32,.40); vase(k,.05,.40,0,h=.16,r=.05,seed=7+sg); books(k,-.12,.40,.05,2,3,.5)
        k.inst('plant',-X+.50,0,sg*4.55,sg,.95); k.inst('plant2',X-.46,0,sg*4.45,2+sg,1.1)
    a=k; a.lathe([(1.55,.002),(1.55,.012),(1.53,.014)],'carpet',1.9,0,0,seg=52,lm=.6); a.disc(1.53,'carpet',1.9,.014,0,52); a.disc(1.38,'rug',1.9,.017,0,52,r2=1.30,lm=.7)
    with k.at(1.9,.014,0): k.cyl(.40,.72,'walnut',0,0,0,r1=.34,seg=32,b=.02); k.cyl(.62,.035,'marbleGreen',0,.72,0,seg=40,b=.01); vase(k,0,.755,0,h=.42,r=.12,seed=77)
    k.lathe([(1.02,LH-.09),(1.10,LH-.09),(1.10,LH-.001)],'brass',1.9,0,0,seg=64,lm=.5); k.lathe([(1.0,LH-.001),(1.0,LH-.09),(1.02,LH-.09)],'brass',1.9,0,0,seg=64,lm=.4); k.disc(.99,'ceil',1.9,LH-.012,0,48,up=False); k.disc(1.0,'led',1.9,LH-.016,0,64,.1,r2=.93,up=False); L_(k,(1.9,LH-.05,0),60,(1.8,1.8))
    for x in (.0,3.8): [spot(k,x,LH-.003,z,30,1.45) for z in (-3.7,0,3.7)]
    for x in (-3.6,): [spot(k,x,LH-.003,z,24,1.4) for z in (-3.6,3.6)]
    L_(k,(5.2,LH-.06,0),40,(.06,9.0),(.35,-1,0)); [k.quad((5.14,LH-.004,-4.6),(5.14,LH-.004,4.6),(5.20,LH-.004,4.6),(5.20,LH-.004,-4.6),'led',.05)]; L_(k,(-5.32,LH-.08,0),34,(.05,8.6),(.2,-1,0))
def lid(k):
    """on the lowest deck the stairwell is closed by a floor, with a small garden under the flight"""
    k.quad((WX0,.001,WZ),(WX1,.001,WZ),(WX1,.001,-WZ),(WX0,.001,-WZ),'terrazzo'); x0,x1,z0,z1=WX0+.05,WX1-.12,-1.40,-.12
    for a,b,c,d in ((x0,x1,z0,z0+.05),(x0,x1,z1-.05,z1),(x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1)): k.box(b-a,.46,d-c,'walnut',(a+b)/2,.001,(c+d)/2,b=.006)
    k.quad((x0,.40,z1),(x1,.40,z1),(x1,.40,z0),(x0,.40,z0),'soil')
    for i,(x,z) in enumerate(((-4.95,-.76),(-4.2,-.95),(-3.5,-.55),(-2.85,-.95),(-2.2,-.6))): k.inst('fern',x,.40,z,i*1.7,.8+.12*(i%3))
def skylid(k):
    """on the top deck the stairwell ends in a ceiling of light"""
    k.quad((WX0,LH+.16,-WZ),(WX1,LH+.16,-WZ),(WX1,LH+.16,WZ),(WX0,LH+.16,WZ),'led',.1); L_(k,((WX0+WX1)/2,LH+.12,0),70,(WX1-WX0-.2,2*WZ-.2))
    balustrade(k,[(WX1,WZ),(WX1,.0)],0); k.quad((WX1-.007,-.40,WZ),(WX1-.007,-.40,-.08),(WX1-.007,.0,-.08),(WX1-.007,.0,WZ),'walnut')
    for i in range(1,5): k.box(.05,.14,2*WZ,'oak',WX0+(WX1-WX0)*i/5,LH+.01,0,b=.006,lm=.6)
    for z in (-.5,.5): k.box(WX1-WX0,.12,.05,'oak',(WX0+WX1)/2,LH+.02,z,b=.006,lm=.6)
def liftwall(k):
    """side wall of the top hall, with a pair of doors; faces -z, stands at z=0"""
    X=5.55; wallz(k,-X,X,0,CH,0,-1,'wallPanel',[(-.90,.90,0,2.30)]); 
    for a,b in ((-X,-1.02),(1.02,X)): k.box(b-a,.11,.03,'walnut',(a+b)/2,0,-.012,b=.005,lm=.6)
    for x in (-3.3,3.3):
        with k.at(x,1.45,-.004,math.pi): frame_art(k,2.0,1.0,seed=4 if x<0 else 1)
        L_(k,(x,2.2,-.24),12,(1.2,.04),(0,-1,.6)); k.box(1.6,.40,.44,'walnut',x,0,-.24,b=.012); k.cushion(1.6,.10,.44,'velvetGreen',x,.40,-.24,puff=.2,e=8,n=12)
def wv(k):
    """corridor wall with a pair of public doors, inner side"""
    h=W/2; ops=[(-.90,.90,0,2.30)]; wallz(k,-h,h,.10,.90,0,1,'wallPanel',ops); wallz(k,-h,h,.94,CH,0,1,'wallGreen',ops)
    for a,b in ((-h,-1.02),(1.02,h)): k.box(b-a,.10,.022,'walnut',(a+b)/2,0,.008,b=.004,lm=.6); k.box(b-a,.045,.018,'walnut',(a+b)/2,.898,.006,b=.004,lm=.6)
    k.box(.07,CH,.05,'walnut',-h,0,.012,b=.008,grain='y',lm=.7)
def vframe(k):
    """frame of a pair of public doors. The wall is z=0 and faces +z; the way through goes to -z"""
    for q in (-.95,.95): k.box(.10,2.30,.09,'brass',q,0,.0,b=.008,lm=.8,skip='+y-z')
    k.box(2.0,.05,.09,'brass',0,2.30,.0,b=.006,lm=.8)
    for q,n in ((-.899,1),(.899,-1)): a=[(q,0,.03),(q,0,-.13),(q,2.30,-.13),(q,2.30,.03)]; k.quad(*(a if n>0 else [a[1],a[0],a[3],a[2]]),'lacquerGreen',.6)
    k.quad((-.9,2.299,-.13),(.9,2.299,-.13),(.9,2.299,.03),(-.9,2.299,.03),'lacquerGreen',.5); k.quad((-.9,.004,.03),(.9,.004,.03),(.9,.004,-.13),(-.9,.004,-.13),'brass',.5)
# ------------------------------------------------------------------ the long gallery
def coffer(k,x0,x1):
    k.quad((x0,GH,0),(x1,GH,0),(x1,GH,GW),(x0,GH,GW),'ceil'); 
    for z in (.42,GW-.42): k.box(x1-x0,.12,.10,'ceil',(x0+x1)/2,GH-.12,z,b=.012,lm=.8); k.quad((x0,GH-.02,z+(.055 if z<1 else -.095)),(x1,GH-.02,z+(.055 if z<1 else -.095)),(x1,GH-.02,z+(.095 if z<1 else -.055)),(x0,GH-.02,z+(.095 if z<1 else -.055)),'led',.05); L_(k,((x0+x1)/2,GH-.07,z+(.11 if z<1 else -.11)),7*(x1-x0),(x1-x0,.04),(0,.75,.9 if z<1 else -.9))
def gfloor(k,x0,x1):
    k.quad((x0,0,GW),(x1,0,GW),(x1,0,0),(x0,0,0),'parquet'); k.box(x1-x0,.012,1.9,'carpet',(x0+x1)/2,0,2.05,b=.003,skip='-x+x-y'); [k.quad((x0,.0135,2.05+q+.03),(x1,.0135,2.05+q+.03),(x1,.0135,2.05+q-.03),(x0,.0135,2.05+q-.03),'brass',.3) for q in (-.86,.86)]
def windows(k,xs,x0,x1,w=2.1,y0=.62,y1=2.28):
    ops=[(x-w/2,x+w/2,y0,y1) for x in xs]; wallz(k,x0,x1,0,GH,GW,-1,'wallPanel',ops); k.box(x1-x0,.11,.03,'walnut',(x0+x1)/2,0,GW-.015,b=.005,lm=.6)
    for x in xs:
        for a,b,c,d in ((x-w/2,y0,x-w/2,y1),(x+w/2,y1,x+w/2,y0),(x-w/2,y1,x+w/2,y1),(x+w/2,y0,x-w/2,y0)): k.quad((a,b,GW),(c,d,GW),(c,d,GW+.24),(a,b,GW+.24),'lacquer',.8)
        for q in (-w/2-.04,w/2+.04): k.box(.10,y1-y0+.10,.06,'walnut',x+q,y0-.10,GW-.02,b=.01,grain='y',lm=.7,skip='+y')
        k.box(w+.18,.10,.06,'walnut',x,y1,GW-.02,b=.01,lm=.7); k.box(w+.24,.05,.28,'marble',x,y0-.035,GW-.13,b=.01); k.quad((x-w/2,y0+.012,GW+.22),(x+w/2,y0+.012,GW+.22),(x+w/2,y0+.012,GW),(x-w/2,y0+.012,GW),'marble',.8); k.quad((x-w/2,y0,GW+.20),(x+w/2,y0,GW+.20),(x+w/2,y1,GW+.20),(x-w/2,y1,GW+.20),'clear'); k.box(.05,y1-y0,.05,'white',x,y0,GW+.20,b=.006,lm=.5); W_(k,x,(y0+y1)/2,GW-.04,w,y1-y0,(0,0,-1))
def gpair(k,x,z,m='velvetRust',r=0,seed=0):
    with k.at(x,0,z,r): coffee(k,.30,.46); [k.inst('tub_'+m,s*.92,.0,.06,-s*(math.pi/2-.25)) for s in (-1,1)]; vase(k,.06,.46,.02,h=.16,r=.05,seed=seed); 
def gm1(k):
    """pictures on one side, the sea on the other"""
    gfloor(k,-4,4); coffer(k,-4,4); windows(k,(-2.7,0,2.7),-4,4); wallz(k,-4,4,.96,GH,0,1,'wallGreen'); wallz(k,-4,4,.10,.92,0,1,'walnut'); k.box(8,.10,.03,'walnut',0,0,.012,b=.005,lm=.6); k.box(8,.05,.035,'walnut',0,.92,.012,b=.006,lm=.6)
    for x,w,h,s in ((-2.6,1.7,1.05,0),(0,1.2,1.2,1),(2.6,1.7,1.05,4)):
        with k.at(x,1.72,.006): frame_art(k,w,h,seed=s)
        k.tube([(x-.42,2.42,.16),(x+.42,2.42,.16)],.016,'brass',8,.5); k.rod((x,2.42,.16),(x,2.46,0),.008,'brass',6,.2); L_(k,(x,2.40,.18),12,(.8,.04),(0,-1,-.62))
    for x in (-1.35,1.35): 
        with k.at(x,0,.24): k.box(.95,.42,.42,'walnut',0,0,0,b=.01); k.cushion(.95,.10,.42,'velvetGreen',0,.42,0,puff=.2,e=8,n=12)
    gpair(k,-1.35,3.42,'velvetRust',math.pi,11); k.inst('plant',1.35,0,3.80,1.,.95)
    k.box(.10,GH,.12,'walnut',-4,0,.05,b=.01,grain='y',lm=.7); k.box(.10,GH,.12,'walnut',-4,0,GW-.05,b=.01,grain='y',lm=.7)
    for x in (-2.7,0,2.7): spot(k,x,GH-.003,2.05,22,1.5)
def gm2(k):
    """glass cabinets with ceramics, and a wall of books"""
    gfloor(k,-4,4); coffer(k,-4,4); windows(k,(-2.7,0,2.7),-4,4); wallz(k,-4,4,0,GH,0,1,'wallPanel'); 
    for cx,kind in ((-2.55,'books'),(0,'china'),(2.55,'books')):
        w=2.3; k.box(w,.62,.44,'walnut',cx,0,.22,b=.008); [k.box(.05,1.75,.36,'walnut',cx+q,.62,.18,b=.005,grain='y',lm=.8) for q in (-w/2+.025,0,w/2-.025)]; k.box(w,.09,.42,'walnut',cx,2.36,.21,b=.008,lm=.8); k.quad((cx-w/2,.62,.012),(cx+w/2,.62,.012),(cx+w/2,2.36,.012),(cx-w/2,2.36,.012),'lacquerGreen'); g=np.random.default_rng(int(cx*10)+40)
        for j,y in enumerate((.62,1.06,1.49,1.92)):
            if j: k.box(w-.05,.03,.33,'walnut',cx,y-.03,.17,b=.004,lm=.8)
            L_(k,(cx,y+.39,.24),5,(w-.2,.05),(0,-1,-.3))
            for sx in (-1,1):
                x=cx+sx*w/4-w/4+.07; end=cx+sx*w/4+w/4-.07
                if kind=='books':
                    while x<end-.05:
                        t=.026+.026*g.random(); h=.22+.10*g.random(); m=['linenGreen','leather','velvetRust','linenBuff','wall','velvetGreen','bronze','bed'][int(g.random()*8)]
                        if g.random()<.05: x+=.09; continue
                        k.box(t-.002,h,.19,m,x+t/2,y,.15+.01*g.random(),b=.003,lm=.6,skip='-y-z'); x+=t
                else: vase(k,(x+end)/2+.05*(g.random()-.5),y,.17,h=.17+.12*g.random(),r=.06+.05*g.random(),mat=['ceramic','ceramicGreen','clay'][int(g.random()*3)],branch=False,seed=int(g.random()*99))
        k.box(w,.02,.46,'marble',cx,.62,.23,b=.004,lm=.8) if False else None
    gpair(k,1.35,3.42,'velvetGreen',math.pi,12); k.inst('plant',-1.35,0,3.80,2.,.95)
    k.box(.10,GH,.12,'walnut',-4,0,.05,b=.01,grain='y',lm=.7); k.box(.10,GH,.12,'walnut',-4,0,GW-.05,b=.01,grain='y',lm=.7)
    for x in (-2.7,0,2.7): spot(k,x,GH-.003,2.05,22,1.5)
def ge(k):
    """the end of the gallery, with a pair of doors at x=-2 looking along +x"""
    x0,x1=-2,2; gfloor(k,x0,x1); coffer(k,x0,x1); windows(k,(.55,),x0,x1); wallz(k,x0,x1,0,GH,0,1,'wallPanel'); k.box(4,.11,.03,'walnut',0,0,.012,b=.005,lm=.6); c=2.05; e=[0,c-.90,c+.90,GW]
    for a,b,y0 in ((0,c-.90,0),(c-.90,c+.90,2.30),(c+.90,GW,0)): k.quad((x0,y0,b),(x0,y0,a),(x0,GH,a),(x0,GH,b),'walnut')
    for q in (-.95,.95): k.box(.07,2.30,.10,'brass',x0+.02,0,c+q,b=.008,lm=.7,skip='+y'); k.quad((x0,0,c+q*.90/.95),(x0-.12,0,c+q*.90/.95),(x0-.12,2.30,c+q*.90/.95),(x0,2.30,c+q*.90/.95),'lacquerGreen',.6)
    k.box(.07,.10,2.0,'brass',x0+.02,2.30,c,b=.008,lm=.7); k.quad((x0,2.30,c-.9),(x0,2.30,c+.9),(x0-.12,2.30,c+.9),(x0-.12,2.30,c-.9),'lacquerGreen',.5); k.quad((x0,.002,c-.9),(x0,.002,c+.9),(x0-.12,.002,c+.9),(x0-.12,.002,c-.9),'brass',.5)
    k.inst('plant',x0+.50,0,.52,.6,1.0); k.inst('plant',x0+.50,0,GW-.55,1.6,1.0)
    with k.at(.5,1.70,.006): frame_art(k,2.0,1.1,seed=5)
    L_(k,(.5,2.36,.18),12,(1.1,.04),(0,-1,-.62)); k.tube([(-.05,2.38,.16),(1.05,2.38,.16)],.016,'brass',8,.5); k.rod((.5,2.38,.16),(.5,2.42,0),.008,'brass',6,.2)
    [spot(k,x,GH-.003,2.05,26,1.5) for x in (-1.0,1.0)]
# ------------------------------------------------------------------ putting pieces in their usual surroundings, and baking
def shifted(ps,d,r=0): 
    m=tr(*d)@ry(r); return [dict(p,P=p['P']@m[:3,:3].T+m[:3,3],N=p['N']@m[:3,:3].T,node='ctx') for p in ps]
def shiftl(ls,d,r=0):
    m=tr(*d)@ry(r); return [dict(l,p=(m@np.array([*l['p'],1.]))[:3],**({'d':m[:3,:3]@np.asarray(l['d'],float)} if 'd' in l else {})) for l in ls]
def take(k,f,*a,**q):
    """run a part on its own and return what it added"""
    n,l,w=len(k.P),len(k.extra['lights']),len(k.extra['portals']); b={i:len(v) for i,v in k.insts.items()}; f(k,*a,**q); return k.P[n:],k.extra['lights'][l:],k.extra['portals'][w:],{i:v[b.get(i,0):] for i,v in k.insts.items()}
def bake_all(k,name,places,ctx,eyes,size,psize,spp,den,sky,only):
    """places: node -> where it stands while being baked; it is written back at its own origin"""
    for n in places:
        ps=[p for p in k.P if p['node']==n]; ot=[p for p in k.P if p['node']!=n]
        if ps: print(n,len(ps),end=' '); bake.orient(ps,eyes(n,ps)); k.P[:]=ot+ps
    k.extra['faced']=1
    for n in k.insts:
        if k.insts[n]: bake.orient(k.protos[n],bake.around(np.concatenate([p['P'] for p in k.protos[n]])),quiet=True)
    import kit as K; wg=K.write_glb
    def back(path,nodes,mats):
        for n,ps in list(nodes.items()):
            if n in places: 
                for p in (ps.values() if isinstance(ps,dict) else ps): p['P']=p['P']-V(*places[n])
        wg(path,nodes,mats)
    bake.write_glb=back; bake.finish(k,name,MATS,OUT,size,psize,spp,('sky','lamps') if sky else ('lamps',),density=den,ctx=ctx)
    f=f'{OUT}/{name}.json'; m=json.load(open(f)); 
    if not sky:
        from PIL import Image
        Image.new('RGB',(4,4)).save(f'{OUT}/{name}-sky.webp'); Image.new('RGB',(4,4)).save(f'{OUT}/{name}-sky-p.webp'); m['sky']=1; m['skyP']=1
    # which props belong to which piece
    m['own']={n:{q:[int(i) for i in idx] for q,idx in d.items()} for n,d in only.items()}; m['places']={n:list(map(float,v)) for n,v in places.items()}
    json.dump(m,open(f,'w'),separators=(',',':'))
def hall(mode,spp=12):
    k=new(60,21); protos(k,['plant','plant2'])
    with k.proto('fern'): plant(k,.75,.02,20,17,'dark')
    places={}; ctx=[]; own={}; X=[]
    def put(n,f,at,*a,**q):
        places[n]=at; c={i:len(v) for i,v in k.insts.items()}
        with k.on(n), k.at(*at): r=take(k,f,*a,**q)
        own[n]={i:list(range(c.get(i,0),len(v))) for i,v in k.insts.items() if len(v)>c.get(i,0)}; return r
    t=put('tube',tube,(0,0,0)); wo=put('wo',side,(0,0,0),CW,-1,.80); wi=put('wi',side,(0,0,0),0,1,-.80); ws=put('ws',side,(W,0,0),CW,-1,1.12,.86); bi=put('bi',side,(W,0,0),0,1,None,.76,(1.5,.75,'brass',1)); wb=put('wb',side,(2*W,0,0),CW,-1,None,.76,(1.5,.75,'brass',5)); cp=put('cap',cap,(-3.5*W,0,CW/2))
    lf=put('leaf',leaf,(.80,0,CW+.055))
    add=lambda r,d,ro=0: (ctx.extend(shifted(r[0],d,ro)),X.extend(shiftl(r[1],d,ro)))
    for i in (-3,-2,-1,1,2,3): add(t,(i*W,0,0))
    for i in (-3,-2,-1,3): add(wo,(i*W,0,0)); add(lf,(i*W,0,0))
    for i in (-3,-2,-1,2,3): add(wi,(i*W,0,0))
    ctx+=shifted(lf[0],(1.12-.80+W,0,0)); [ctx.extend(shifted(lf[0],(i*W-1.60,0,-CW-.11))) for i in (-3,-2,-1,0,2,3)]
    # the lift and stair hall, with the ones above and below, and corridors outside
    LO=(0,0,40.); lb=put('lobby',lambda k:(lobby(k),lobby2(k)),LO); sb=put('stair',stair,LO)
    for dy in (-RISE,RISE): add(lb,(0,dy,0)); add(sb,(0,dy,0))
    # the lowest and the highest hall stand a little apart, so their floors and ceilings get their own light
    add(lb,(0,0,40)); add(sb,(0,0,40)); put('lid',lid,(0,0,80.)); add(lb,(0,0,80)); put('skylid',skylid,(0,0,120.)); lw=put('lw',liftwall,(0,0,125.1)); put('wv',wv,(-60,0,0)); put('vframe',vframe,(-60,0,20)); L_(k,(-60,2.2,1.0),22,(3,.8)); L_(k,(-60,2.4,21.2),16,(1.6,.8),(0,-1,-.5)); L_(k,(-60,2.4,18.6),16,(1.6,.8),(0,-1,.5))
    for sg in (-1,1):
        for i in (-2,-1,0,1,2):
            o=(i*W,0,40.+sg*(5.1+(0 if sg>0 else 0))); r=0 if sg>0 else math.pi; add([ [dict(p,P=p['P']) for p in t[0]],t[1] ],o,r); add([wo[0],wo[1]],o,r)
            if abs(i)==2: add([bi[0] and shifted(bi[0],(-W,0,0)),shiftl(bi[1],(-W,0,0))],o,r)
    # doors of the lifts, standing closed in front of dark shafts
    with k.on('lleaf'): places['lleaf']=(20,0,0); r=take(k,lambda k:None)
    with k.on('lleaf'), k.at(20,0,0): lleaf(k); L_(k,(0,2.4,-1.2),12,(1,1),(0,-1,.6)); L_(k,(0,2.4,1.2),12,(1,1),(0,-1,-.6))
    q=[p for p in k.P if p['node']=='lleaf']; 
    for z in (-2.7,0,2.7):
        for s in (-1,1): ctx+=shifted(shifted(q,(-20,0,0)),(5.53+.06,0,40+z+s*.30),math.pi/2)
    with k.on('vleaf'), k.at(24,0,0): vleaf(k); L_(k,(0,2.6,-1.3),14,(1,1),(0,-1,.6)); L_(k,(0,2.6,1.3),14,(1,1),(0,-1,-.6))
    places['vleaf']=(24,0,0); put('car',car,(30,0,0)); ctx+=shifted(shifted(q,(-20,0,0)),(30-.30,0,-.03)); ctx+=shifted(shifted(q,(-20,0,0)),(30.30,0,-.03))
    k.extra['lights']+=X
    def eyes(n,ps):
        a=np.array(places[n]); 
        if n in('leaf','lleaf','vleaf'): return a+np.array([(x,y,z) for x in (-.8,0,.8) for y in (.4,1.4,2.4) for z in (-1.0,1.0)])
        if n=='car': return a+np.array([(x,y,z) for x in (-.5,0,.5) for y in (.6,1.5,2.0) for z in (.3,.9,1.4)])
        if n in('lobby','stair'): return a+np.array([(x,y,z) for x in (-.8,1.2,4.6) for y in (.7,1.6) for z in (-4.6,-3,-1.6,1.6,3,4.6)]+[(x,y,z) for x in (-3.0,-4.2) for y in (.7,1.6) for z in (-4.5,-2.2,2.2,4.5)]+[(-3,2.2,.7),(-4.6,3.0,0),(-3,3.7,-.7),(-2.3,4.4,-.7),(-3,.5,-.7),(-2.2,1.5,-.7),(-4.6,1.0,0)])
        if n=='lid': return a+np.array([(x,y,z) for x in (-1,-3,-5) for y in (.8,1.7) for z in (-2.4,2.4)]+[(-.6,1.6,-.7),(-3,1.8,-.7)])
        if n=='skylid': return a+np.array([(x,1.6,z) for x in (-5,-3.5,-1) for z in (-2.4,0,2.4)])
        if n=='lw': return a+np.array([(x,y,-1.2) for x in (-4,-2,0,2,4) for y in (.7,1.6,2.2)])
        if n in('wv','vframe'): return a+np.array([(x,y,z) for x in (-1.2,0,1.2) for y in (.6,1.6,2.0) for z in ((.6,1.2) if n=='wv' else (1.0,-.05,.5))])
        z=CW/2-a[2]; return np.array([(a[0]+x,y,CW/2) for x in (-1.6,-.8,0,.8,1.6)+((3,) if n=='cap' else ()) for y in (.5,1.6,2.1)])
    print('hall tris',k.tris(),'ctx',len(ctx),'lights',len(k.extra['lights']))
    if mode=='preview':
        VV=(((-1.4,1.6,.55),(6,1.3,.75),72),((3.6,1.6,43.6),(-3.5,1.2,39.4),80),((-.9,1.6,36.4),(4.6,1.2,40.6),80),((30,1.6,.15),(30.1,1.35,1.7),84),((1.6,1.6,77.6),(-4,.9,80.2),76),((3.6,1.6,117.4),(-3.4,1.6,121.6),84)); W0=[int(q) for q in os.environ.get('ONLY','0,1,2,3,4,5').split(',')]
        for i,(c,l,f) in ((i,VV[i]) for i in W0): bake.preview(f'/tmp/w-hall{i}.jpg',[p for p in k.P]+bake.expand(k,False)+ctx,dict(MATS,mirror=dict(c=(.8,.8,.8),r=.02,m=1)),c,l,f,(960,600),20,k.extra['lights'],sky=0,exposure=1.2)
        return
    bake_all(k,'hall',places,ctx,eyes,2048,512,spp,75,False,own)
def gallery(mode,spp=12):
    k=new(50,22); protos(k,['plant','tub_velvetRust','tub_velvetGreen']); places={}; own={}; ctx=[]; X=[]; PX=[]
    def put(n,f,at):
        places[n]=at; c={i:len(v) for i,v in k.insts.items()}
        with k.on(n), k.at(*at):
            w=len(k.extra['portals']); r=take(k,f)
            for p in k.extra['portals'][w:]: p['p']=tuple(np.array(p['p'])+V(*at))
        own[n]={i:list(range(c.get(i,0),len(v))) for i,v in k.insts.items() if len(v)>c.get(i,0)}; return r
    e=put('ge',ge,(0,0,0)); a=put('gm1',gm1,(6,0,0)); b=put('gm2',gm2,(14,0,0))
    ctx+=shifted(a[0],(16,0,0)); X+=shiftl(a[1],(16,0,0)); PX+=[dict(p,p=tuple(np.array(p['p'])+V(16,0,0))) for p in a[2]]
    k.extra['lights']+=X; k.extra['portals']+=PX
    def eyes(n,ps): c=np.array(places[n]); h=(1.4,0,-1.2) if n=='ge' else (-3,-1.5,0,1.5,3); return np.array([(c[0]+x,y,z) for x in h for y in (.6,1.6) for z in (1.4,2.1,2.9)])
    print('gallery tris',k.tris(),'ctx',len(ctx))
    if mode=='preview':
        for i,(c,l,f) in enumerate((((1.2,1.6,2.6),(14,1.3,1.8),76),((14,1.6,2.9),(3,1.3,1.6),76),((4.6,1.6,1.6),(-2,1.4,2.2),80))): bake.preview(f'/tmp/w-gal{i}.jpg',[p for p in k.P]+bake.expand(k,False)+ctx,MATS,c,l,f,(960,600),20,k.extra['lights'],sky=1.4,exposure=.6)
        return
    bake_all(k,'gallery',places,ctx,eyes,2048,1024,spp,60,True,own)
if __name__=='__main__':
    mode,which=sys.argv[1],sys.argv[2].split(','); n=int(sys.argv[3]) if len(sys.argv)>3 else 12
    for w in which: dict(hall=hall,gallery=gallery)[w](mode,n)
