"""Furniture and small things, all built in code. Every piece stands on y=0 round its own origin.
Local +z is the front of a piece."""
from kit import *
import zlib
def _s(*a): return zlib.crc32(repr(a).encode())%9999
def leg(k,x,z,h,r0=.02,r1=.012,mat='brass',lean=0): k.tube([(x,h,z),(x*(1+lean),0,z*(1+lean))],[r0,r1],mat,8,.4)
def lamp_table(k,mat='brass',h=.46,shade=True,r=.15):
    k.cyl(.075,.018,mat,b=.005,seg=18,lm=.6); k.cyl(.011,h-.12,mat,0,.018,0,seg=8,lm=.4); k.lathe([(.03,.03),(.045,.06),(.05,.10),(.035,.15),(.018,.18)],'ceramicGreen',seg=16,lm=.6)
    k.lathe([(r,h-.20),(r*.72,h)],'shade',seg=22,lm=.3); k.disc(r*.70,'shade',y=h-.012,seg=16,lm=.1)
    k.extra['lights'].append(dict(t='POINT',p=(k.M[-1]@np.array([0,h-.12,0,1]))[:3],w=9,rad=.09,c=(1,.70,.40)))
def downlight(k,x,y,z,w=11,a=1.5,r=.045,c=(1,.80,.56),show=True):
    if show:
        with k.at(x,y,z,m=rx(math.pi)): k.disc(r*1.45,'brass',y=.004,seg=16,r2=r,lm=.2); k.disc(r,'bulb',y=.002,seg=12,lm=.1)
    k.extra['lights'].append(dict(t='SPOT',p=(k.M[-1]@np.array([x,y-.02,z,1]))[:3],w=w,a=a,bl=.8,rad=.03,c=c))
def bed(k,w=1.8,l=2.05,throw='linenGreen',scat=('velvetBuff','linenGreen'),seed=1):
    """head at -z, foot at +z"""
    k.box(w-.10,.20,l-.10,'walnut',0,.05,0,b=.01,lm=.4); k.box(w+.02,.12,l,'wallPanel',0,.22,0,b=.03,lm=.6)
    k.cushion(w,.26,l,'bed',0,.33,0,puff=.25,e=9,n=16,seed=seed)
    # duvet: one sheet draped over the mattress with soft folds and an overhang
    r=np.random.default_rng(seed); nu,nv=46,40; u=np.linspace(-1,1,nu); v=np.linspace(0,1,nv); ov=.30; W=w/2+.02
    ph=r.random(12)*TAU; z0,z1=-l/2+.56,l/2+.02; G=np.zeros((nu,nv,3)); top=.615
    def surf(s,d):
            z=min(z0+d,z1); down=max(0,(z0+d)-z1); uu=s/(W+ov)
            if True: x=np.clip(s,-W,W); side=abs(s)-W if abs(s)>W else 0; h=top+.028*math.exp(-((abs(uu)-.32)/.4)**2)
            fold=.012*math.sin(s*9+ph[0]+2*math.sin(z*3+ph[1]))*math.sin(z*5+ph[2])+.009*math.sin(z*13+ph[3]+1.5*math.sin(s*4+ph[4]))+.006*math.sin((s+z)*21+ph[5])
            y=h+fold; yy=y-side*1.0-down*1.0; out=.020*math.sin((z if side else s)*17+ph[6])*min(1,(side+down)*8)+.012*math.sin((z if side else s)*37+ph[7])*min(1,(side+down)*5)
            if side: x=np.sign(s)*(W+.035*min(1,side*9)+out*.8); 
            zz=z+(.035*min(1,down*9)+out*.8 if down else 0)
            return V(x,max(yy,.17),zz)
    for j,vv in enumerate(v):
        for i,uu in enumerate(u): G[i,j]=surf(uu*(W+ov),vv*(z1-z0+ov))
    # turn the hard edge of the bed into a roll
    from scipy.ndimage import gaussian_filter
    for q in (1,): G[...,q]=gaussian_filter(G[...,q],(.7,.7))
    k.grid(G,'bed',flip=True)
    # folded-back edge
    zf=z0+.02; F=np.array([[(uu*(W+.05*0),top+.055+.012*math.sin(uu*7+ph[8])-.10*max(0,abs(uu)-.93)*8*.3,zf+t*.36+.012*math.sin(uu*11+ph[9])) for t in np.linspace(0,1,7)] for uu in u]); F[:,0,1]-=.03; F[:,-1,1]-=.025; k.grid(F,'linen',flip=True)
    # throw across the foot, lying on the duvet
    n1,n2=70,16; H=np.zeros((n1,n2,3)); D=z1-z0; g=np.array([[surf((-1+2*i/(n1-1))*(W+.27),D-.62+.50*j/(n2-1)+.012*math.sin(i*.31+ph[10])) for j in range(n2)] for i in range(n1)])
    N=np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1)); N=unit(N); N=np.where(N[...,1:2]<-.2,-N,N); c=np.where(np.abs(g[...,0:1])>W-.02,np.sign(g[...,0:1]),0); N=np.where(np.abs(c)>0,np.concatenate([c*1.0,N[...,1:2]*.4,N[...,2:3]*.2],-1),N); N=unit(N); th=.020+.010*np.sin(np.arange(n2)*.9+ph[11])[None,:,None]; H=g+N*th; H[:,0]-=N[:,0]*.018; H[:,-1]-=N[:,-1]*.018
    k.grid(H,throw,flip=True)
    for sx in (-1,1):
        q=w/4
        k.pillow(w/2-.06,.20,.50,'bed',sx*q,.60,-l/2+.19,m=rx(.95)@tr(0,-.02,0),seed=seed+3+sx); k.pillow(w/2-.10,.18,.46,'bed',sx*q,.59,-l/2+.36,m=rx(.72),seed=seed+7+sx)
    k.pillow(.52,.17,.52,scat[0],-.30,.62,-l/2+.52,m=rx(1.0)@ry(.05),seed=seed+11); k.pillow(.52,.17,.52,scat[0],.30,.62,-l/2+.52,m=rx(1.0)@ry(-.06),seed=seed+12); k.pillow(.60,.14,.32,scat[1],0,.62,-l/2+.68,m=rx(1.0),seed=seed+13)
def headboard(k,w,h=1.18,n=9,mat='velvetGreen'):
    """channelled panel against a wall at -z"""
    s=w/n
    for i in range(n): k.cushion(s-.006,h-.06,.085,mat,-w/2+s*(i+.5),.06,.03,puff=.35,e=5,n=8,lm=.8)
    k.box(w+.06,.035,.10,'walnut',0,h,.03,b=.006); k.box(w+.06,.06,.06,'walnut',0,0,.02,lm=.5)
def nightstand(k,w=.42,d=.38,h=.50,mat='walnut'):
    k.box(w,h-.16,d,mat,0,.12,0,b=.008); k.box(w+.02,.022,d+.02,'marble',0,h-.04,0,b=.006); k.box(w-.04,.012,.012,'brass',0,h-.20,d/2+.005,lm=.4); k.box(w-.05,.12,d-.05,'black',0,0,-.01,lm=.3)
def books(k,x,y,z,n=3,seed=0,r=0):
    g=np.random.default_rng(seed); yy=y
    for i in range(n):
        h=.018+g.random()*.018; k.box(.15+g.random()*.05,h,.21+g.random()*.03,g.choice(['linenGreen','linenBuff','paper','linenRust','lacquerGreen']),x,yy,z,r=r+g.normal(0,.18),b=.002,lm=.7); yy+=h
def carafe(k,x,y,z):
    with k.at(x,y,z):
        k.lathe([(.001,.004),(.045,.004),(.055,.03),(.052,.10),(.025,.16),(.022,.21),(.028,.225)],'clear',seg=16); k.lathe([(.001,.006),(.042,.006),(.05,.03),(.048,.09)],'clear',seg=14); k.disc(.047,'clear',y=.092,seg=14)
def glass_(k,x,y,z,h=.09,r=.032):
    with k.at(x,y,z): k.lathe([(.001,.003),(r*.9,.003),(r,h)],'clear',seg=14)
def wineglass(k,x,y,z,fill=False,h=.20):
    with k.at(x,y,z): k.lathe([(.034,.0),(.032,.004),(.004,.010),(.0035,h*.45),(.012,h*.5),(.036,h*.68),(.034,h*.88),(.029,h)],'clear',seg=14); fill and k.lathe([(.002,h*.5),(.020,h*.56),(.034,h*.70)],'wine',seg=12)
def vase(k,x,y,z,mat='ceramic',h=.24,r=.07,branch=True,seed=0):
    with k.at(x,y,z):
        k.lathe([(r*.55,0),(r*.9,h*.18),(r,h*.42),(r*.72,h*.72),(r*.38,h*.9),(r*.46,h),(r*.36,h*.97),(r*.3,h*.8)],mat,seg=22,sharp=(6,))
        if branch:
            g=np.random.default_rng(seed)
            for i in range(7):
                a=g.random()*TAU; L=.26+g.random()*.22; b=.25+g.random()*.45; p=[V(0,h*.8,0)+V(math.cos(a)*b*t**1.5*L,L*t,math.sin(a)*b*t**1.5*L) for t in np.linspace(0,1,6)]; k.tube(p,.0028,'bark',5,.2)
                for q in range(2,6):
                    for s in (-1,1): leaf(k,p[q],a+s*(.9+g.random()*.5),.055+g.random()*.035,.026,.5+g.random()*.4)
def leaf(k,p,a,l,w,up=.4,mat='leaf',droop=.4,n=5):
    d=V(math.cos(a),0,math.sin(a)); sd=V(-math.sin(a),0,math.cos(a)); u=np.linspace(0,1,n); c=np.asarray(p)+d*(u*l*math.cos(up))[:,None]+V(0,1,0)*(u*l*math.sin(up)-droop*l*u**2)[:,None]; ww=w*np.sin(np.clip(u*.96+.03,0,1)*math.pi)**.8
    G=np.stack([c-sd*ww[:,None]+V(0,1,0)*(ww*.25)[:,None],c,c+sd*ww[:,None]+V(0,1,0)*(ww*.25)[:,None]],1); U=np.stack([np.stack([u*0+.3,0*u+v],-1) for v in (-.1,0,.1)],1); k.grid(G,mat,.5,uvs=U)
def plant(k,h=1.5,pot=.24,n=22,seed=0,mat='ceramic',big=True):
    """broad-leaved pot plant"""
    k.lathe([(pot*.72,0),(pot*.98,pot*.5),(pot,pot*1.5),(pot*.9,pot*1.52),(pot*.86,pot*1.35)],mat,seg=26,sharp=(2,3)); k.disc(pot*.87,'soil',y=pot*1.36,seg=18,lm=.5); g=np.random.default_rng(seed)
    for i in range(n):
        a=i*2.4+g.random()*.5; t=i/n; L=h*(.42+.55*t)*(.85+.3*g.random()); lean=(1-t)*.72+.10; p=[V(0,pot*1.3,0)+V(math.cos(a)*lean*L*s**1.6*.75,L*s,math.sin(a)*lean*L*s**1.6*.75) for s in np.linspace(0,1,6)]; k.tube(p,.007,'leaf',5,.25); leaf(k,p[-1],a+g.normal(0,.3),.42*(.7+.5*g.random()) if big else .2,.115 if big else .05,.55-.3*(1-t),droop=.75,n=8)
def sofa(k,w=1.7,d=.86,mat='boucle',seats=2,cush=('velvetGreen','linenBuff'),seed=2,arm=True,h=.76):
    for x in (-w/2+.1,w/2-.1):
        for z in (-d/2+.1,d/2-.1): leg(k,x,z,.13,.018,.013,'brass')
    k.box(w-.04,.14,d-.06,mat,0,.13,0,b=.03,lm=.7); a=.15 if arm else 0; sw=(w-2*a)/seats
    for i in range(seats): x=-w/2+a+sw*(i+.5); k.cushion(sw-.01,.17,d-.20,mat,x,.26,.07,puff=.4,e=6,n=12,seed=seed+i); k.cushion(sw-.012,.42,.20,mat,x,.40,-d/2+.23,m=rx(-.14),puff=.5,e=5,n=12,seed=seed+i+4)
    k.cushion(w,h-.24,.17,mat,0,.22,-d/2+.09,puff=.25,e=7,n=12)
    if arm:
        for sx in (-1,1): k.cushion(.17,.36,d-.04,mat,sx*(w/2-.085),.22,.01,puff=.3,e=6,n=10)
    if cush: k.pillow(.46,.16,.46,cush[0],-w/2+a+.24,.44,.02,m=rx(1.15)@ry(.2),seed=seed+9); k.pillow(.46,.15,.46,cush[1],w/2-a-.24,.44,.03,m=rx(1.1)@ry(-.25),seed=seed+10)
def armchair(k,mat='velvetRust',legs='brass',seed=3):
    """tub chair: curved shell and a round seat"""
    n=20; a=np.linspace(-.15*math.pi,1.15*math.pi,n); t=np.linspace(0,1,7); 
    def shell(r,off): 
        G=np.zeros((n,7,3))
        for i,q in enumerate(a):
            hh=.40+.30*math.sin(np.clip((q)/math.pi,0,1)*math.pi)**.9
            for j,v in enumerate(t): rr=r+.04*v; G[i,j]=(math.cos(q)*rr,.20+(hh-.0)*v,-math.sin(q)*rr*.96)
        return G
    A=shell(.40,0);B_=shell(.31,0); k.grid(A,mat,N=None) ; k.grid(B_[::-1],mat)
    top=np.stack([A[:,-1],(A[:,-1]+B_[:,-1])/2+V(0,.028,0),B_[:,-1]],1); k.grid(top,mat,.6); 
    for e in (0,-1): c=np.stack([A[e],(A[e]+B_[e])/2+(V(0,0,.03)),B_[e]],1); k.grid(c,mat,.5)
    k.cushion(.66,.17,.64,mat,0,.27,.05,puff=.45,e=3.2,n=12,seed=seed); k.cyl(.33,.07,mat,0,.19,0,seg=20,lm=.4)
    for q in (.25,.75,1.25,1.75): leg(k,.26*math.cos(q*math.pi),.26*math.sin(q*math.pi),.20,.015,.010,legs,.12)
def chair(k,mat='velvetGreen',frame='walnut',arms=False):
    """dining chair"""
    for sx in (-1,1): k.tube([(sx*.20,.44,.19),(sx*.215,0,.215)],[.017,.011],frame,8,.4); k.tube([(sx*.20,.44,-.19),(sx*.215,0,-.24)],[.017,.011],frame,8,.4)
    k.box(.45,.05,.45,frame,0,.40,0,b=.015,lm=.4); k.cushion(.48,.09,.47,mat,0,.435,.005,puff=.45,e=5,n=10)
    n=9;a=np.linspace(-.72,.72,n); 
    for r,fl in ((.255,0),(.205,1)):
        G=np.array([[(math.sin(q)*r*(.98+.05*v),.50+v*.37-.05*abs(q)**2*v,-math.cos(q)*r+.03-.07*v) for v in np.linspace(0,1,6)] for q in a]); k.grid(G if fl else G[::-1],mat)
        if fl==0: O=G
        else: I=G
    T=np.stack([O[:,-1],(O[:,-1]+I[:,-1])/2+V(0,.02,0),I[:,-1]],1); k.grid(T,mat,.5); Bt=np.stack([I[:,0],(O[:,0]+I[:,0])/2-V(0,.012,0),O[:,0]],1); k.grid(Bt,mat,.3)
    for e in (0,-1): M=(O[e]+I[e])/2; M[-1,1]+=.02; M[0,1]-=.012; k.grid(np.stack([O[e],M,I[e]],1),mat,.3)
    for sx in (-1,1): k.tube([(sx*.19,.42,-.19),(sx*.175,.56,-.225)],.013,frame,6,.3)
def stool(k,mat='leather',h=.74,frame='brass'):
    k.cushion(.40,.09,.40,mat,0,h-.09,0,puff=.4,e=2.4,n=10); k.cyl(.17,.02,frame,0,h-.11,0,seg=16,lm=.4)
    for q in (.25,.75,1.25,1.75): leg(k,.14*math.cos(q*math.pi),.14*math.sin(q*math.pi),h-.1,.013,.010,frame,.42)
    t=np.linspace(0,TAU,17)[:-1]; k.tube(np.stack([.185*np.cos(t),0*t+.26,.185*np.sin(t)],-1),.009,frame,6,.3,close=True)
def coffee(k,r=.38,h=.40,top='marbleGreen'): k.lathe([(r-.01,h-.03),(r,h-.024),(r,h-.006),(r-.008,h)],top,seg=36,sharp=(1,2)); k.disc(r-.008,top,y=h,seg=36); k.disc(r-.01,top,y=h-.03,seg=36,up=False,lm=.2); k.lathe([(.17,0),(.16,.02),(.05,.10),(.04,h*.6),(.12,h-.03)],'brass',seg=24,sharp=(1,),lm=.5)
def round_table(k,r=.5,h=.74,cloth=True,mat='bed'):
    if cloth:
        n=65;a=np.linspace(0,TAU,n); v=np.linspace(0,1,8); fold=lambda q:1+.0*q; G=np.zeros((n,8,3))
        for i,q in enumerate(a):
            for j,t in enumerate(v): w=t**1.3*(.045*math.sin(q*11)+.02*math.sin(q*23+1)); R=r+.012+w+.03*t; G[i,j]=(math.cos(q)*R,h-.004-t*(h-.05),-math.sin(q)*R)
        k.grid(G[:, ::-1],mat,.7,True); k.disc(r+.012,mat,y=h,seg=48)
    else: k.lathe([(r-.02,h-.035),(r,h-.02),(r-.004,h)],'walnut',seg=36,sharp=(1,)); k.disc(r-.004,'walnut',y=h,seg=36); k.lathe([(.26,0),(.25,.025),(.05,.09),(.045,h-.04)],'brass',seg=22,sharp=(1,),lm=.5)
def setting(k,x,z,r,seed=0,h=.74,food=False):
    """plate, cutlery, napkin, two glasses. r: guest looks towards the centre along -z"""
    with k.at(x,h,z,r):
        k.lathe([(.001,.004),(.085,.004),(.135,.016),(.137,.020),(.132,.020),(.086,.009),(.001,.008)][::1],'ceramic',seg=26,lm=.7); k.lathe([(.001,.012),(.06,.012),(.095,.024),(.090,.026),(.055,.016),(.001,.016)],'ceramic',seg=22,lm=.7)
        for xx,w in ((-.17,.016),(-.20,.014),(.17,.013),(.195,.018)): k.box(w,.004,.20,'chrome',xx,.001,.0,b=.001,lm=.3)
        k.pillow(.10,.03,.17,'linen',0,.024,0,seed=seed,n=8,wrinkle=.002); wineglass(k,.15,0,-.17,h=.21); wineglass(k,.22,0,-.12,h=.17)
def tv(k,w=1.1,h=.62): k.box(w,h,.03,'black',0,0,.0,b=.006,lm=.4); k.quad((-w/2+.012,.012,.0165),(w/2-.012,.012,.0165),(w/2-.012,h-.012,.0165),(-w/2+.012,h-.012,.0165),'screen')
def frame_art(k,w,h,mat='brass',seed=0):
    for a in ((0,h/2+.012,w+.05,.024),(0,-h/2-.012,w+.05,.024)): k.box(a[2],a[3],.03,mat,a[0],a[1]-a[3]/2,.015,b=.003,lm=.4)
    for s in (-1,1): k.box(.024,h,.03,mat,s*(w/2+.012),-h/2,.015,b=.003,lm=.4)
    k.quad((-w/2,-h/2,.012),(w/2,-h/2,.012),(w/2,h/2,.012),(-w/2,h/2,.012),'art')
    p=k.P[-1]; g=seed%4; p['uv']=np.array([[0,0],[1,0],[1,1],[0,1]],float)*np.array([.25,1])+np.array([g*.25,0])
def round_mirror(k,r=.36,mat='brass'):
    with k.at(m=rx(math.pi/2)): k.disc(r,'mirror',y=.018,seg=40)
    t=np.linspace(0,TAU,41)[:-1]; k.tube(np.stack([r*np.cos(t),r*np.sin(t),0*t+.018],-1),.016,mat,8,.5,close=True)
def door(k,w=.84,h=2.05,mat='walnut',number=None):
    """hinged door in a frame, on a wall at z=0, seen from +z"""
    k.box(w,h,.05,mat,0,0,.0,b=.004); 
    for x in (-w/2-.035,w/2+.035): k.box(.07,h+.07,.09,'lacquerGreen',x,0,.01,b=.006,lm=.6)
    k.box(w+.14,.07,.09,'lacquerGreen',0,h,.01,b=.006,lm=.6)
    for s in (-1,1):
        with k.at(w/2-.07,1.0,s*.026): k.box(.045,.16,.008,'brass',0,-.08,0,b=.003,lm=.4); k.tube([(0,0,0),(0,0,s*.045),(-.11,0,s*.05)],.009,'brass',8,.4,cap=True)
    k.quad((-.015,1.5,.028),(.015,1.5,.028),(.015,1.53,.028),(-.015,1.53,.028),'black',.2)
def wardrobe(k,w,h=2.25,d=.58,mat='walnut',n=None):
    n=n or max(1,round(w/.55)); k.box(w,h,d-.02,mat,0,0,-.01,b=.004,lm=.8,grain='y'); s=w/n
    for i in range(n): x=-w/2+s*(i+.5); k.box(s-.006,h-.09,.02,mat,x,.07,d/2-.005,b=.003,grain='y'); k.box(.014,.9,.02,'brass',x+(s/2-.05)*(1 if i%2==0 else -1),.75,d/2+.015,b=.003,lm=.4)
    k.box(w-.02,.06,.02,'black',0,0,d/2-.02,lm=.3)
def bar_bottle(k,x,y,z,seed=0,h=None):
    g=np.random.default_rng(seed); h=h or .26+g.random()*.07; r=.032+g.random()*.012; m=['ceramicGreen','clear','leather','clear','wine','velvetBuff'][seed%6]
    with k.at(x,y,z): k.lathe([(r*.96,0),(r,.008),(r,h*.58),(r*.45,h*.72),(r*.36,h*.95),(r*.42,h)],m,seg=12,lm=.4); k.lathe([(r+.001,h*.2),(r+.001,h*.42)],'paper',seg=12,lm=.4); k.cyl(r*.4,.02,'brass',0,h,0,seg=8,lm=.2)
def chandelier(k,r,n,y,drop=.6,seed=0,w=60):
    """rings of glass blades round warm light"""
    for q,(rr,dy,m) in enumerate(((r,0,n),(r*.68,-drop*.45,int(n*.7)),(r*.38,-drop*.85,int(n*.45)))):
        t=np.linspace(0,TAU,49)[:-1]; k.sweep([(-.02,-.03),(.02,-.03),(.02,.03),(-.02,.03)],np.stack([rr*np.cos(t),0*t+y+dy,rr*np.sin(t)],-1),'brass',.3,close=True); k.sweep([(-.012,-.012),(.012,-.012),(.012,.012),(-.012,.012)],np.stack([rr*np.cos(t),0*t+y+dy-.045,rr*np.sin(t)],-1),'led',.1,close=True)
        for i in range(m):
            a=TAU*i/m
            with k.at(rr*math.cos(a),y+dy-.06,-rr*math.sin(a),a): k.box(.05,.34,.012,'frost',0,-.34,0,lm=.1)
    k.extra['lights'].append(dict(t='AREA',p=(k.M[-1]@np.array([0,y-drop-.3,0,1]))[:3],w=w,s=(r*1.6,r*1.6),c=(1,.78,.50))); k.extra['lights'].append(dict(t='AREA',p=(k.M[-1]@np.array([0,y+.1,0,1]))[:3],w=w*.35,s=(r*1.6,r*1.6),d=(0,1,0),c=(1,.78,.50)))
def lounge_bed(k,mat='cushion',frame='teak'):
    k.box(.70,.055,2.0,frame,0,.24,0,b=.012,lm=.6)
    for a in (-.3,.3):
        for z in (-.85,.85): k.box(.055,.25,.055,frame,a,0,z,b=.006,lm=.3)
    k.cushion(.68,.09,1.30,mat,0,.295,.34,puff=.3,e=8,n=10)
    with k.at(0,.32,-.33,m=rx(.62)): k.cushion(.68,.09,.74,mat,0,0,-.36,puff=.3,e=8,n=10); k.cushion(.46,.09,.16,'linenGreen',0,.08,-.62,puff=.5,e=4,n=8)
    k.box(.30,.07,.44,'bed',0,.375,.62,b=.03,lm=.6)
