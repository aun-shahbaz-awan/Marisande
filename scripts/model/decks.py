"""The ship opened up: small, light versions of every cabin and place, drawn the way an architect's
model shows them, with the walls cut at head height."""
import sys, os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *; from hull import *; from mats import M as MATS, hx
import bake
OUT=os.path.join(os.path.dirname(__file__),'../../public/m'); W=PLAN['module']; HW=2.2
MATS.update({n:dict(c=hx(v)) for n,v in dict(mwall='#dcd7c9',mcut='#173f3a',mfloor='#b99a72',mcarpet='#b5a98f',mcorr='#24574f',mbed='#ece8de',mgreen='#1f5a50',mbuff='#c98f3e',mrust='#94452f',mwood='#6b4730',mtile='#8fb8ae',mwhite='#eeece4',mbrass='#b88c48',mdark='#20302d',mteak='#a9855c',mshut='#8d958e',mred='#7a2320',mstage='#101615',mstone='#cfc3a8').items()})
MATS['mlamp']=dict(c=(1,.9,.75),e=5,ec=(1,.74,.46)); MATS['mglass']=dict(c=(1,1,1),glass=1,nobake=1); MATS['mwater']=dict(c=(.03,.2,.19),nobake=1)
k=Kit(density=30,seed=5); k.extra['lights']=[]
def B(w,h,d,m,x,y,z,r=0,b=.02,lm=1,skip='-y'): k.box(w,h,d,m,x,y,z,r,b=b,lm=lm,skip=skip)
def wall(x0,z0,x1,z1,h=HW,t=.09):
    L=math.hypot(x1-x0,z1-z0); r=-math.atan2(z1-z0,x1-x0)
    with k.at((x0+x1)/2,0,(z0+z1)/2,r): k.box(L+t,h-.03,t,'mwall',0,0,0,skip='-y+y',lm=.8); k.box(L+t+.01,.03,t+.012,'mcut',0,h-.03,0,skip='-y',lm=.5)
def lamp(x,y,z,w=14): k.extra['lights'].append(dict(t='POINT',p=(k.M[-1]@np.array([x,y,z,1.]))[:3],w=w,rad=.08,c=(1,.74,.44)))
def bedm(w,l,x,z,r,throw): 
    with k.at(x,0,z,r): B(w+.06,.26,l,'mwood',0,0,0); B(w,.30,l-.04,'mbed',0,.26,0,b=.07); B(w+.03,.05,.5,throw,0,.55,l/2-.42,b=.02); [B(w/2-.12,.14,.42,'mwhite',s*w/4,.54,-l/2+.30,b=.05) for s in (-1,1)]; [B(.42,.13,.34,throw,s*.28,.60,-l/2+.58,b=.05) for s in (-1,1)]; B(w+1.0,1.05,.10,'mgreen',0,0,-l/2-.05,b=.03)
def stand(x,z): B(.42,.50,.38,'mwood',x,0,z); k.cyl(.035,.22,'mbrass',x,.5,z,seg=6,lm=.3); k.lathe([(.14,.70),(.10,.92)],'mlamp',x,0,z,seg=10,lm=.2); lamp(x,.8,z,7)
def sofam(w,x,z,r,m='mwhite'):
    with k.at(x,0,z,r): B(w,.40,.82,m,0,.06,0,b=.06); B(w,.40,.20,m,0,.40,-.32,b=.06); [B(.17,.25,.82,m,s*(w/2-.09),.38,0,b=.05) for s in (-1,1)]; B(.42,.36,.14,'mgreen',-w/2+.42,.45,-.14,b=.05); B(.42,.36,.14,'mbuff',w/2-.42,.45,-.14,b=.05)
def chairm(x,z,r,m='mrust'):
    with k.at(x,0,z,r): B(.46,.44,.46,m,0,.02,0,b=.05); B(.46,.42,.10,m,0,.42,-.20,b=.04)
def bathm(x0,x1,z1,door):
    k.quad((x0,.03,z1),(x1,.03,z1),(x1,.03,.03),(x0,.03,.03),'mtile'); wall(x0,z1+.02,x1+.04,z1+.02); wall(x1+.02,.0,x1+.02,door[0]); wall(x1+.02,door[1],x1+.02,z1)
    k.quad((x0,.05,.86),(x1-.5,.05,.86),(x1-.5,1.9,.86),(x0,1.9,.86),'mglass'); k.quad((x1-.5,.05,.86),(x0,.05,.86),(x0,1.9,.86),(x1-.5,1.9,.86),'mglass'); B(1.05,.82,.46,'mwood',x0+.56,0,z1-.26); k.lathe([(.12,.82),(.19,.94)],'mwhite',x0+.56,0,z1-.26,seg=14,lm=.4); k.disc(.17,'mwhite',x0+.56,.88,z1-.26,12,.3); B(.36,.42,.52,'mwhite',x1-.32,0,z1-.32,b=.08); lamp(x0+.8,1.8,z1/2,9)
def cabin(kind):
    w=2*W if kind=='suite' else W; d={'inside':5.0,'sea':6.0,'balcony':6.8,'suite':6.8}[kind]; X=w/2-.045
    k.quad((-w/2,.022,d),(w/2,.022,d),(w/2,.022,0),(-w/2,.022,0),'mfloor' if kind=='suite' else 'mcarpet')
    wall(-w/2,0,-w/2,d); 
    if kind=='suite': wall(-w/2,0,-1.18,0); wall(-.28,0,w/2,0)
    else: wall(-w/2,0,.42,0); wall(1.18,0,w/2,0)
    if kind=='inside': wall(-w/2,d,w/2,d); k.quad((1.5,.4,d-.06),(-1.5,.4,d-.06),(-1.5,2.0,d-.06),(1.5,2.0,d-.06),'mlamp',.3); lamp(0,1.3,d-.6,10)
    if kind=='sea': wall(-w/2,d,w/2,d,.72); [wall(a,d,b,d) for a,b in ((-w/2,-1.25),(1.25,w/2))]; k.quad((1.25,.72,d),(-1.25,.72,d),(-1.25,2.1,d),(1.25,2.1,d),'mglass'); B(2.7,.5,.7,'mwood',0,0,d-.40); B(2.6,.12,.66,'mwhite',0,.5,d-.40,b=.04); [B(.44,.34,.14,m,x,.62,d-.16,b=.05) for x,m in ((-.9,'mgreen'),(.9,'mrust'))]
    if kind in('balcony','suite'):
        for g in ([(-1.5,1.35)] if kind=='balcony' else [(-3.35,-.5),(.35,3.2)]): k.quad((g[1],.03,d),(g[0],.03,d),(g[0],2.1,d),(g[1],2.1,d),'mglass'); k.quad((g[0],.03,d),(g[1],.03,d),(g[1],2.1,d),(g[0],2.1,d),'mglass'); [B(.06,2.15,.08,'mdark',x,0,d,b=0) for x in (g[0],(g[0]+g[1])/2,g[1])]
        [wall(a,d,b,d) for a,b in ([(-w/2,-1.5),(1.35,w/2)] if kind=='balcony' else [(-w/2,-3.35),(-.5,.35),(3.2,w/2)])]
    if kind!='suite':
        zb={'inside':1.95,'sea':2.05,'balcony':2.15}[kind]; bathm(-w/2+.06,.30,zb,(zb-1.05,zb-.40)); B(.58,HW-.02,zb-.45,'mwood',X-.31,0,zb/2,b=.01,lm=.6)
        zc={'inside':3.25,'sea':3.22,'balcony':3.44}[kind]; bw=1.8 if kind=='balcony' else 1.6; bedm(bw,2.0,-w/2+1.18,zc,math.pi/2,{'inside':'mbuff','sea':'mrust','balcony':'mgreen'}[kind]); stand(-w/2+.35,zc-bw/2-.28); stand(-w/2+.35,zc+bw/2+.28)
        B(.44,.72,1.7,'mwood',X-.24,0,zc,b=.02); B(.03,.56,.95,'mdark',X-.03,1.1,zc-.4,b=0); chairm(X-.75,zc+.3,math.pi/2)
        if kind=='balcony': sofam(1.6,-w/2+.52,5.68,math.pi/2); k.cyl(.31,.40,'mgreen',-.62,0,5.66,seg=16,b=.02,lm=.5)
    else:
        bathm(.95,3.60,2.36,(1.30,2.0)); wall(.92,0,.92,1.30); wall(.92,2.02,.92,2.40); wall(.92,2.40,3.66,2.40); bedm(1.9,2.05,2.12,3.60,0,'mrust'); stand(.90,2.75); stand(3.34,2.75)
        B(.10,HW-.1,1.95,'mwood',.05,0,3.49,b=.01); B(.34,.46,1.7,'mgreen',-.16,0,3.49); sofam(2.35,-3.10,4.35,math.pi/2); k.cyl(.45,.38,'mgreen',-1.95,0,4.35,seg=20,b=.02,lm=.5); chairm(-1.95,5.85,math.pi); chairm(-.95,5.2,-math.pi/2-.4); k.disc(1.6,'mstone',-1.95,.03,4.5,28,.5)
        k.cyl(.54,.74,'mwood',-2.45,0,1.42,seg=20,b=.02,lm=.6); [chairm(-2.45+.75*math.sin(a),1.42+.75*math.cos(a),a+math.pi,'mgreen') for a in np.arange(4)*math.pi/2+.78]; B(1.7,.9,.46,'mgreen',-2.55,0,.30); B(.86,HW-.02,.6,'mwood',.42,0,.36,b=.01)
        k.lathe([(.40,.06),(.46,.55),(.42,.56),(.36,.15)],'mwhite',2.98,0,5.98,seg=20,m=sc(1,1,1.45)); k.disc(.38,'mtile',2.98,.40,5.98,18,.3); lamp(-2.45,1.5,1.42,16); lamp(-3.3,1.4,2.9,14); B(.3,1.3,.3,'mgreen',-3.3,0,6.0,b=.12)
def lobby(n,atr=False):
    """lifts and stairs in the core; n modules long, both sides open to the corridors"""
    L=n*W; k.quad((-L/2,.024,5.1),(L/2,.024,5.1),(L/2,.024,-5.1),(-L/2,.024,-5.1),'mstone')
    if atr: return
    for sx in (-1,1):
        for z in (-3.3,-1.1,1.1,3.3): B(1.9,HW,1.9,'mwall',sx*(L/2-1.1),0,z,b=.02,skip='-y'); B(1.92,.03,1.92,'mcut',sx*(L/2-1.1),HW,z,b=0,lm=.4); B(.05,1.95,1.1,'mbrass',sx*(L/2-2.07),0,z,b=0,lm=.4)
    for i in range(9): B(.30,.24*(i+1)/2+.02,2.0,'mwhite',-1.2+.3*i,0,-1.2,b=.01,lm=.6); B(.30,.24*(i+1)/2+1.1,2.0,'mwhite',1.2-.3*i,0,1.2,b=.01,lm=.6)
    [lamp(x,2.0,z,16) for x in (-1.0,1.0) for z in (-4,4)]
def tables(P,n=4,m='mgreen'):
    for x,z in P: k.cyl(.58 if n>2 else .42,.74,'mbed',x,0,z,seg=16,b=.02,lm=.6); [chairm(x+(.86 if n>2 else .7)*math.sin(a),z+(.86 if n>2 else .7)*math.cos(a),a+math.pi,m if n>2 else 'mbuff') for a in np.arange(n)*TAU/n+.7]
def restaurant():
    ox=-84.; yb=4.2; xs=np.linspace(-101.0,-67.0,36); w=hb(xs,yb+.3)-.3; k.poly(np.concatenate([np.stack([xs-ox,-w],-1),np.stack([xs-ox,w],-1)[::-1]]),'mfloor',.02)
    for x in (-92.0,-87.2,-82.4,-77.6):
        for sg in (-1,1):
            a=np.linspace(-.18*math.pi,1.18*math.pi,17); G=np.array([[(x-ox+r*math.cos(q),y,sg*(3.35+ (r*math.sin(q)))) for r,y in ((1.1,0),(1.1,.48),(1.5,.48),(1.5,1.15),(1.72,1.15),(1.72,0))] for q in a]); k.grid(G if sg<0 else G[::-1],'mgreen'); k.cyl(.6,.74,'mwood',x-ox,0,sg*3.35,seg=16,b=.02,lm=.6)
            tables([(x-ox,sg*7.6)]); lamp(x-ox,2.4,sg*3.3,60)
    tables([(x-ox,sg*(float(hb(x,yb+1))-2.1)) for x in np.arange(-95.2,-69,3.1) for sg in (-1,1)],2); tables([(-98.6-ox,z) for z in (-6.6,-3.3,0,3.3,6.6)],2); B(28,.02,2.2,'mcorr',-1,.02,0,b=0); [lamp(x,2.6,0,90) for x in (-10,-1,8)]
    B(.3,3.0,20,'mwood',15.7,0,0,b=.02)
def theatre():
    X0,X1,Z=-17.,17.,11.7; XC=25.; k.poly([(X0,-Z),(X1,-Z),(X1,Z),(X0,Z)],'mred',.02); 
    for i in range(14):
        r=19.4+1.12*i; y=.17*i; a=math.asin(min(.99,11.4/r)); t=np.linspace(-a,a,29); G=np.array([[(XC-(r+q)*math.cos(u),yy,(r+q)*math.sin(u)) for q,yy in ((-.6,0),(-.6,y+.02),(.52,y+.02))] for u in t]); i and k.grid(G,'mred',.6)
        for lo,hi in ((-11.0,-4.9),(-3.7,3.7),(4.9,11.0)):
            u=np.linspace(math.asin(max(-.99,lo/r)),math.asin(min(.99,hi/r)),12); 
            for q,h0,h1,ww in ((-.12,.0,.46,.50),(.18,.0,.96,.14)): G=np.array([[(XC-(r+q+e)*math.cos(v),y+yy,(r+q+e)*math.sin(v)) for e,yy in ((-ww/2,h0),(-ww/2,h1),(ww/2,h1),(ww/2,h0))] for v in u]); k.grid(G,'mrust',.6)
    k.poly([(6.4,-Z),(X1,-Z),(X1,Z),(6.4,Z)],'mstage',.95); k.wall([(6.4,-Z),(6.4,Z)],0,.95,'mwood',False,out=False); k.lathe([(1.7,.95),(1.7,1.3)],'mwhite',9.4,0,0,seg=26); k.disc(1.7,'mwhite',9.4,1.3,0,26)
    [B(.5,3.0,3.0,'mgreen',6.9,0,s*10.2,b=.03) for s in (-1,1)]; k.extra['lights'].append(dict(p=V(9,3.2,0),w=420,s=(3,6),c=(1,.82,.6))); [lamp(x,2.8,z,60) for x in (-12,-4) for z in (-7,7)]
def atriumm(floor=True):
    t=lambda r,n=48:np.stack([r*np.cos(np.linspace(0,TAU,n+1)[:-1]),r*np.sin(np.linspace(0,TAU,n+1)[:-1])],-1); q=[(-10.1,-11),(10.1,-11),(10.1,11),(-10.1,11)]; k.poly(q,'mstone' if floor else 'mcorr',.03,[t(5.2 if floor else 6.3)]); k.poly(t(5.2 if floor else 6.3),'mgreen' if floor else 'mdark',.03 if floor else .025); 
    if not floor: G=np.array([[(r*math.cos(a),y,r*math.sin(a)) for r,y in ((6.3,.03),(6.3,1.05),(6.4,1.05),(6.4,.03))] for a in np.linspace(0,TAU,49)]); k.grid(G,'mbrass',.4,True)
    for i in range(20):
        a=math.radians(-20+11*i); b=a+math.radians(11); y=(.17 if floor else .17)*(i+1); P=lambda r,u,yy:(r*math.cos(u),yy,r*math.sin(u)); 
        if y>3.4: break
        k.quad(P(2.7,b,y),P(4.35,b,y),P(4.35,a,y),P(2.7,a,y),'mwhite'); k.quad(P(2.7,a,y-.17),P(4.35,a,y-.17),P(4.35,a,y),P(2.7,a,y),'mwhite',.6); k.quad(P(4.35,a,y-.3),P(4.35,b,y-.3),P(4.35,b,y+.12),P(4.35,a,y+.12),'mgreen',.5); k.quad(P(2.7,b,y-.3),P(2.7,a,y-.3),P(2.7,a,y+.12),P(2.7,b,y+.12),'mgreen',.5)
    [k.cyl(.25,2.6,'mgreen',7.55*math.cos((i+.5)*TAU/8),0,7.55*math.sin((i+.5)*TAU/8),seg=10,lm=.6) for i in range(8)]
    if floor: B(.7,1.1,8.6,'mgreen',-8.0,0,0); B(.5,2.0,8.6,'mwood',-9.7,0,0); [k.cyl(.17,.72,'mrust',-7.2,0,z,seg=10,b=.03,lm=.4) for z in np.linspace(-3.8,3.8,8)]; [(k.cyl(.42,.4,'mgreen',x,0,z,seg=14,b=.02,lm=.5),[chairm(x+1.1*math.sin(a),z+1.1*math.cos(a),a+math.pi) for a in (0,2.1,4.2)]) for x,z in ((-4.2,7.9),(3.8,8.2),(-4.4,-8.0))]; B(1.5,.9,1.9,'mstage',5.2,.1,-7.8,b=.2)
    [lamp(6.9*math.cos(a),2.5,6.9*math.sin(a),40) for a in np.arange(6)*TAU/6]
def spam():
    ox=48.; O=side(10,20,D[10]['y'],13.9,57); P=[(33.1-ox,-13.9)]+[(p[0]-ox-.15,p[1]) for p in O if p[0]>=57-1e-6]+[(33.1-ox,13.9)]; k.poly(P,'mstone',.03)
    a=np.linspace(0,math.pi/2,12); F=float(FRONT(D[10]['y']))-2.4; e=2.55; q=[(57+(F-57)*math.sin(u)**(2/e)-ox,-9.2*math.cos(u)**(2/e)) for u in a]; A=q+[(x,-z) for x,z in q[::-1][1:]]+[(3.8,9.2),(3.8,-9.2)]; k.slab(A,0,.62,'mwhite','mwhite'); c=np.array(A).mean(0); In=[tuple(c+(np.array(p)-c)*.93) for p in A]; k.poly(In,'mwater',.63,lm=.1)
    for sg in (-1,1): B(4.6,HW,6.2,'mwall',-12.5,0,sg*9.5,b=.02); B(4.62,.04,6.22,'mcut',-12.5,HW,sg*9.5,b=0,lm=.4)
    B(.5,1.05,5.2,'mwood',-13.5,0,0); [B(2.0,.38,.7,'mbed',.9,0,z,b=.06) for z in (-2.2,-.6,1.0,2.6,4.2,5.8)]; [lamp(x,2.5,z,60) for x in (-6,4) for z in (-8,0,8)]
PARTS=dict(inside=lambda:cabin('inside'),sea=lambda:cabin('sea'),balcony=lambda:cabin('balcony'),suite=lambda:cabin('suite'),lobby3=lambda:lobby(3),lobby4=lambda:lobby(4,True),restaurant=restaurant,theatre=theatre,atrium=lambda:atriumm(True),atriumup=lambda:atriumm(False),spa=spam)
if __name__=='__main__':
    # each part stands alone on a grid while the light is worked out
    pos={}
    for i,(n,f) in enumerate(PARTS.items()):
        pos[n]=(i%4*60.,0,i//4*60.)
        with k.on('m-'+n), k.at(*pos[n]): f()
    print('deck minis tris',k.tris(),{n:sum(len(p['T']) for p in k.P if p['node']=='m-'+n) for n in PARTS})
    for n in PARTS:
        ps=[p for p in k.P if p['node']=='m-'+n]; ot=[p for p in k.P if p['node']!='m-'+n]
        if ps: print(n,end=''); bake.orient(ps,bake.around(np.concatenate([p['P'] for p in ps]))[8:]); k.P[:]=ot+ps
    nb=[p for p in k.P if not MATS[p['mat']].get('nobake')]; un=[p for p in k.P if MATS[p['mat']].get('nobake')]; print('den',pack(nb,2048,40,pad=1,minpx=2)); 
    for p in un: p['uv2']=np.zeros((len(p['P']),2))
    if 'preview' in sys.argv:
        for n in ('balcony','suite','atrium','restaurant'): x,_,z=pos[n]; s=9 if n in('balcony','suite') else 34; bake.preview(f'/tmp/m-{n}.jpg',[p for p in k.P if p['node']=='m-'+n],MATS,(x-s*.5,s*.9,z+3+s*.8),(x,0,z+(3 if s<20 else 0)),50,(700,500),12,k.extra['lights'],sky=1.2)
        sys.exit()
    meta={}; q='quick' in sys.argv
    for kd in ('sky','lamps'): meta[kd]=bake.save_lm(f'{OUT}/decks-{kd}.webp',bake.bake_image('decks',nb,MATS,un,2048,10 if q else 24,k.extra['lights'],kd,3),84)
    for p in k.P: p['P']=p['P']-np.array(pos[p['node'][2:]])
    write_glb(f'{OUT}/decks.raw.glb',merge(k.P),MATS); json.dump(meta,open(f'{OUT}/decks.json','w')); print(meta)
