"""Small modelling kit used to build every model in the project.

Coordinates are the same as in the site: x forward (bow), y up, z to starboard, metres.
Each surface is a patch with its own rectangular light-map chart, so light maps pack
tightly and never need an unwrap. Blender (as a Python module) is only used to
calculate the light.
"""
import numpy as np, json, struct, math, os
from contextlib import contextmanager
import mapbox_earcut as earcut

TAU = math.tau
def V(*a): return np.array(a, dtype=float)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1.]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def tr(x,y,z): m = np.eye(4); m[:3,3] = (x,y,z); return m
def sc(x,y=None,z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True); n[n < 1e-12] = 1; return v / n

class Kit:
    def __init__(s, density=40, seed=1):
        s.M = [np.eye(4)]; s.node = 'room'; s.P=[]; s.density = density; s.lm = 1.0
        s.rng = np.random.default_rng(seed); s.protos = {}; s.insts = {}; s.colliders = []; s.extra = {}
    # ---- transform stack
    @contextmanager
    def at(s, x=0, y=0, z=0, r=0, m=None):
        t = tr(x,y,z) @ ry(r)
        if m is not None: t = t @ m
        s.M.append(s.M[-1] @ t)
        try: yield s
        finally: s.M.pop()
    @contextmanager
    def on(s, node=None, lm=None):
        n, l = s.node, s.lm
        if node is not None: s.node = node
        if lm is not None: s.lm = lm
        try: yield s
        finally: s.node, s.lm = n, l
    # ---- base patch
    def patch(s, P, N, T, uv, lmuv, size, mat, lm=None, flip=False):
        """P,N (n,3) T (m,3) uv metres, lmuv 0..1 in the chart, size (w,h) metres"""
        M = s.M[-1]; P = np.asarray(P,float); N = np.asarray(N,float)
        P2 = P @ M[:3,:3].T + M[:3,3]
        Ni = np.linalg.inv(M[:3,:3]).T; N2 = unit(N @ Ni.T)
        T = np.asarray(T,int)
        if (np.linalg.det(M[:3,:3]) < 0) != flip: T = T[:, ::-1]
        if flip: N2 = -N2
        # triangles always face the way their normals point
        if len(T):
            g=np.cross(P2[T[:,1]]-P2[T[:,0]],P2[T[:,2]]-P2[T[:,0]]); d=np.einsum('ij,ij->i',g,N2[T].mean(1))
            if d.sum()<0: T=T[:, ::-1]
        k = np.cbrt(abs(np.linalg.det(M[:3,:3])))
        s.P.append(dict(P=P2,N=N2,T=T,uv=np.asarray(uv,float),l=np.asarray(lmuv,float),w=size[0]*k,h=size[1]*k,mat=mat,node=s.node,lm=(s.lm if lm is None else lm)))
    def grid(s, G, mat, lm=None, closeu=False, N=None, uvs=None, flip=False, uvo=(0,0)):
        """G (nu,nv,3) surface; normal is dG/du x dG/dv"""
        G = np.asarray(G,float); nu,nv = G.shape[:2]
        if N is None:
            if closeu:
                E = np.concatenate([G[-2:-1],G,G[1:2]],0); du = (E[2:]-E[:-2])
            else: du = np.gradient(G,axis=0)
            dv = np.gradient(G,axis=1); N = np.cross(du,dv)
            bad = np.linalg.norm(N,axis=-1) < 1e-10
            if bad.any():
                # poles: borrow the neighbouring row's average
                for i,j in zip(*np.where(bad)):
                    jj = j+1 if j < nv/2 else j-1
                    N[i,j] = N[:,jj].mean(0) if closeu else N[i,jj]
            N = unit(N)
        lu = np.linalg.norm(np.diff(G,axis=0),axis=-1).mean(1); lv = np.linalg.norm(np.diff(G,axis=1),axis=-1).mean(0)
        cu = np.concatenate([[0],np.cumsum(lu)]); cv = np.concatenate([[0],np.cumsum(lv)])
        w = max(cu[-1],1e-4); h = max(cv[-1],1e-4)
        U,Vv = np.meshgrid(cu,cv,indexing='ij')
        uv = np.stack([U+uvo[0],Vv+uvo[1]],-1) if uvs is None else np.asarray(uvs)
        l = np.stack([U/w,Vv/h],-1)
        i = np.arange(nu*nv).reshape(nu,nv); a,b,c,d = i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]
        T = np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)])
        s.patch(G.reshape(-1,3),N.reshape(-1,3),T,uv.reshape(-1,2),l.reshape(-1,2),(w,h),mat,lm,flip)
        pole=[j for j in (0,nv-1) if np.ptp(G[:,j],axis=0).max()<1e-4]
        if pole: s.P[-1]['pole']=(pole,nu,nv)
    def quad(s, a,b,c,d, mat, lm=None, uvo=(0,0), rot=False, div=1):
        """a b c d counter-clockwise seen from the front"""
        a,b,c,d = map(lambda p: np.asarray(p,float),(a,b,c,d))
        w = (np.linalg.norm(b-a)+np.linalg.norm(c-d))/2; h = (np.linalg.norm(d-a)+np.linalg.norm(c-b))/2
        n = unit(np.cross(b-a,d-a)); n = n if np.linalg.norm(n) else V(0,1,0)
        uv = np.array([[0,0],[w,0],[w,h],[0,h]])+np.asarray(uvo)
        if rot: uv = uv[:, ::-1]
        s.patch([a,b,c,d],[n]*4,[[0,1,2],[0,2,3]],uv,[[0,0],[1,0],[1,1],[0,1]],(w,h),mat,lm)
    # ---- solids
    def box(s, w,h,d, mat, x=0,y=0,z=0, r=0, b=0.0, lm=None, skip='', grain='', seg=1, m=None):
        """box centred on x,z standing on y. skip: any of '+x -x +y -y +z -z'. grain 'y' turns the texture on uprights"""
        with s.at(x,y,z,r,m):
            X,Y,Z = w/2,h,d/2; b = min(b,w*.49,h*.49,d*.49); off = s.rng.random(2)*3
            x0,x1,y0,y1,z0,z1 = -X,X,0,Y,-Z,Z
            faces = {
             '+y':([(x0,z1),(x1,z1),(x1,z0),(x0,z0)],lambda p:(p[0],y1,p[1]),(0,1,0)),
             '-y':([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],lambda p:(p[0],y0,p[1]),(0,-1,0)),
             '+z':([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lambda p:(p[0],p[1],z1),(0,0,1)),
             '-z':([(x1,y0),(x0,y0),(x0,y1),(x1,y1)],lambda p:(p[0],p[1],z0),(0,0,-1)),
             '+x':([(z1,y0),(z0,y0),(z0,y1),(z1,y1)],lambda p:(x1,p[1],p[0]),(1,0,0)),
             '-x':([(z0,y0),(z1,y0),(z1,y1),(z0,y1)],lambda p:(x0,p[1],p[0]),(-1,0,0))}
            lo = V(x0,y0,z0)+b; hi = V(x1,y1,z1)-b
            keep = [k for k in faces if k not in skip]
            for k in keep:
                c,f,n = faces[k]; Q = np.array([f(p) for p in c],float); n = V(*n)
                ax = np.argmax(abs(n)); 
                if b>0:
                    for q in range(3):
                        if q!=ax: Q[:,q] = np.clip(Q[:,q],lo[q],hi[q])
                ww = np.linalg.norm(Q[1]-Q[0]); hh = np.linalg.norm(Q[3]-Q[0])
                uv = np.array([[0,0],[ww,0],[ww,hh],[0,hh]])+off
                turn = (grain=='y' and ax!=1) or (grain=='z' and ax==1) or (grain=='x' and ax==0)
                if turn: uv = uv[:, ::-1]
                l2 = (lm if lm is not None else s.lm)*(0.35 if k=='-y' else 1)
                s.patch(Q,[n]*4,[[0,1,2],[0,2,3]],uv,[[0,0],[1,0],[1,1],[0,1]],(ww,hh),mat,l2)
            if b>0:
                # chamfers take their normals from the faces they join, so edges catch light softly
                P=[];N=[];T=[]
                def vert(sx,sy,sz,ax):
                    p = V(hi[0] if sx>0 else lo[0], hi[1] if sy>0 else lo[1], hi[2] if sz>0 else lo[2])
                    sg = (sx,sy,sz)[ax]; p[ax] = (V(x1,y1,z1) if sg>0 else V(x0,y0,z0))[ax]
                    n = V(0,0,0); n[ax]=sg; P.append(p);N.append(n); return len(P)-1
                S=(-1,1)
                for a1,a2 in ((0,1),(1,2),(0,2)):
                    a3 = 3-a1-a2
                    for s1 in S:
                        for s2 in S:
                            nm = {0:'x',1:'y',2:'z'}
                            f1 = ('+' if s1>0 else '-')+nm[a1]; f2 = ('+' if s2>0 else '-')+nm[a2]
                            if f1 in skip or f2 in skip: continue
                            ids=[]
                            for s3,ax in ((-1,a1),(1,a1),(1,a2),(-1,a2)):
                                g=[0,0,0]; g[a1]=s1;g[a2]=s2;g[a3]=s3; ids.append(vert(*g,ax))
                            a_,b_,c_ = P[ids[0]],P[ids[1]],P[ids[2]]; nn = np.cross(b_-a_,c_-a_); want = N[ids[0]]+N[ids[2]]
                            if nn@want<0: ids=ids[::-1]
                            T += [[ids[0],ids[1],ids[2]],[ids[0],ids[2],ids[3]]]
                for sx in S:
                    for sy in S:
                        for sz in S:
                            f=[('+' if q>0 else '-')+c for q,c in ((sx,'x'),(sy,'y'),(sz,'z'))]
                            if any(q in skip for q in f): continue
                            ids=[vert(sx,sy,sz,a) for a in range(3)]
                            nn=np.cross(P[ids[1]]-P[ids[0]],P[ids[2]]-P[ids[0]])
                            if nn@V(sx,sy,sz)<0: ids=ids[::-1]
                            T.append(ids)
                if T:
                    P=np.array(P); uv=np.stack([P[:,0]+P[:,2],P[:,1]],-1)
                    s.patch(P,N,T,uv,np.stack([(P[:,0]-x0)/w,(P[:,1]-y0)/h],-1),(min(w,.12),min(h,.12)),mat,lm)
    def lathe(s, prof, mat, x=0,y=0,z=0, seg=24, lm=None, a0=0,a1=TAU, sharp=(), m=None, r=0):
        """prof: list of (radius,y) from bottom to top, outside surface. sharp: indexes where the profile creases"""
        prof=np.asarray(prof,float); cuts=[0]+sorted(sharp)+[len(prof)-1]
        with s.at(x,y,z,r,m):
            t=np.linspace(a0,a1,seg+1)
            for i,j in zip(cuts[:-1],cuts[1:]):
                p=prof[i:j+1]
                G=np.stack([np.outer(np.cos(t),p[:,0]),np.tile(p[:,1],(seg+1,1)),-np.outer(np.sin(t),p[:,0])],-1)
                dp=np.gradient(p,axis=0) if len(p)>2 else np.tile(p[1]-p[0],(2,1)); nn=unit(np.stack([dp[:,1],-dp[:,0]],-1))
                N=np.stack([np.outer(np.cos(t),nn[:,0]),np.tile(nn[:,1],(seg+1,1)),-np.outer(np.sin(t),nn[:,0])],-1)
                s.grid(G,mat,lm,True,N)
    def cyl(s, r0,h, mat, x=0,y=0,z=0, r1=None, seg=20, cap=True, lm=None, b=0, m=None):
        r1=r0 if r1 is None else r1
        if b: s.lathe([(r0,0),(r1,h-b),(r1-b*.3,h-b*.3),(r1-b,h)],mat,x,y,z,seg,lm,m=m); rt=r1-b
        else: s.lathe([(r0,0),(r1,h)],mat,x,y,z,seg,lm,m=m); rt=r1
        if cap:
            with s.at(x,y,z,0,m): s.disc(rt,mat,y=h,seg=seg,lm=lm)
    def disc(s, r, mat, x=0,y=0,z=0, seg=24, lm=None, r2=0, up=True):
        t=np.linspace(0,TAU,seg+1)
        if r2>0:
            G=np.stack([np.outer(np.cos(t),[r,r2]),np.full((seg+1,2),float(y)),-np.outer(np.sin(t),[r,r2])],-1)+V(x,0,z)
            N=np.zeros_like(G);N[...,1]=1 if up else -1
            s.grid(G,mat,lm,N=N if up else -N,uvs=G[...,[0,2]],flip=not up); return
        c=np.stack([np.cos(t[:-1]),-np.sin(t[:-1])],-1); P=np.concatenate([[[x,y,z]],np.stack([x+r*c[:,0],np.full(seg,float(y)),z+r*c[:,1]],-1)])
        i=np.arange(seg); T=np.stack([np.zeros(seg,int),1+i,1+(i+1)%seg],-1)
        N=np.tile(V(0,1,0),(len(P),1)); L=np.concatenate([[[.5,.5]],.5+c*.5])
        s.patch(P,N,T,P[:,[0,2]],L,(2*r,2*r),mat,lm,flip=not up)
    def poly(s, pts, mat, y=0, holes=(), up=True, lm=None, uvrot=False, fn=None):
        """flat polygon in x,z (list of points), with holes"""
        rings=[np.asarray(pts,float)]+[np.asarray(h,float) for h in holes]
        A=np.concatenate(rings); ends=np.cumsum([len(r) for r in rings]).astype(np.uint32)
        T=earcut.triangulate_float64(A,ends).reshape(-1,3).astype(int)
        P=np.stack([A[:,0],np.full(len(A),float(y)) if fn is None else fn(A),A[:,1]],-1)
        if len(T):
            n=np.cross(P[T[0,1]]-P[T[0,0]],P[T[0,2]]-P[T[0,0]])
            if n[1]<0: T=T[:, ::-1]
        lo=A.min(0); sz=np.maximum(A.max(0)-lo,1e-4)
        s.patch(P,np.tile(V(0,1,0),(len(P),1)),T,A[:, ::-1] if uvrot else A,(A-lo)/sz,sz,mat,lm,flip=not up)
    def wall(s, pts, y0,y1, mat, close=True, lm=None, out=True, smooth=None, u0=0):
        """vertical walls along x,z points. out: normals to the right of travel. smooth: angle under which corners are rounded"""
        A=np.asarray(pts,float); A=np.concatenate([A,A[:1]]) if close else A
        if smooth is None:
            u=u0
            for a,b in zip(A[:-1],A[1:]):
                L=np.linalg.norm(b-a)
                if L<1e-6: continue
                p=[(b[0],y0,b[1]),(a[0],y0,a[1]),(a[0],y1,a[1]),(b[0],y1,b[1])]
                if out: s.quad(*p,mat,lm,uvo=(-u-L,y0))
                else: s.quad(p[1],p[0],p[3],p[2],mat,lm,uvo=(u,y0))
                u+=L
        else:
            G=np.stack([np.stack([A[:,0],np.full(len(A),float(y)),A[:,1]],-1) for y in (y0,y1)],1)
            d=np.gradient(A,axis=0)
            if close: d[0]=d[-1]=A[1]-A[-2]
            n=unit(np.stack([-d[:,1],d[:,0]],-1)); n = -n if out else n
            # split at corners
            idx=[0]
            for i in range(1,len(A)-1):
                a=unit(A[i]-A[i-1]);b=unit(A[i+1]-A[i])
                if a@b<math.cos(smooth): idx.append(i)
            idx.append(len(A)-1); u=u0
            for i,j in zip(idx[:-1],idx[1:]):
                seg=A[i:j+1]; dd=np.gradient(seg,axis=0) if len(seg)>2 else np.tile(seg[1]-seg[0],(2,1)); nn=unit(np.stack([-dd[:,1],dd[:,0]],-1)); nn=nn if out else -nn
                N=np.stack([np.stack([nn[:,0],0*nn[:,0],nn[:,1]],-1)]*2,1)
                g=G[i:j+1]; c=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(seg,axis=0),axis=1))])+u; u=c[-1]
                uv=np.stack([np.stack([c,np.full(len(c),float(y))],-1) for y in (y0,y1)],1)
                cr=np.cross(g[1,0]-g[0,0],g[0,1]-g[0,0]); f=(cr@N[0,0])<0
                if f: s.grid(g[::-1],mat,lm,N=N[::-1],uvs=uv[::-1])
                else: s.grid(g,mat,lm,N=N,uvs=uv)
    def slab(s, pts, y0,y1, mat, side=None, bottom=None, holes=(), lm=None, smooth=math.radians(30)):
        A=np.asarray(pts,float); ar=np.sum(A[:,0]*np.roll(A[:,1],-1)-np.roll(A[:,0],-1)*A[:,1])
        s.poly(A,mat,y1,holes,True,lm)
        s.poly(A,bottom or side or mat,y0,holes,False,lm)
        s.wall(A,y0,y1,side or mat,True,lm,out=ar>0,smooth=smooth)
        for h in holes:
            H=np.asarray(h,float); a2=np.sum(H[:,0]*np.roll(H[:,1],-1)-np.roll(H[:,0],-1)*H[:,1])
            s.wall(H,y0,y1,side or mat,True,lm,out=a2<0,smooth=smooth)
    def tube(s, pts, r, mat, seg=8, lm=None, cap=False, close=False):
        A=np.asarray(pts,float)
        if close: A=np.concatenate([A,A[:1]])
        d=unit(np.gradient(A,axis=0))
        if close: d[0]=d[-1]=unit((A[1]-A[-2])[None])[0]
        up=V(0,1,0) if abs(d[0]@V(0,1,0))<.95 else V(1,0,0); R=[]
        n=unit(np.cross(d[0],up)[None])[0]
        for i in range(len(A)):
            n=n-d[i]*(n@d[i]); n=unit(n[None])[0]; R.append((n,np.cross(d[i],n)))
        t=np.linspace(0,TAU,seg+1); rr=np.broadcast_to(np.asarray(r,float),(len(A),))
        N=np.stack([np.outer(np.cos(t),q[0])+np.outer(np.sin(t),q[1]) for q in R],1)
        G=A[None]+N*rr[None,:,None]
        g=np.cross(G[1,0]-G[0,0],G[0,1]-G[0,0])@N[0,0]
        s.grid(G if g>0 else G[::-1],mat,lm if lm is not None else s.lm*.5,N=N if g>0 else N[::-1])
        if cap:
            for i,sg in ((0,-1),(-1,1)):
                c=A[i]; P=np.concatenate([[c],G[:-1,i]]); k=np.arange(seg)
                T=np.stack([0*k,1+k,1+(k+1)%seg],-1); nn=d[i]*sg
                if np.cross(P[2]-P[0],P[1]-P[0])@nn>0: T=T[:, ::-1]
                s.patch(P,np.tile(nn,(len(P),1)),T,P[:,:2],np.tile([.5,.5],(len(P),1)),(.02,.02),mat,lm)
    def rod(s,a,b,r,mat,seg=8,lm=None,cap=False): s.tube([a,b],r,mat,seg,lm,cap)
    def sweep(s, prof, path, mat, lm=None, close=False, up=(0,1,0), smooth=False, cap=True):
        """sweep a closed 2D profile (side,up) along a path"""
        A=np.asarray(path,float); A=np.concatenate([A,A[:1]]) if close else A; prof=np.asarray(prof,float); up=np.asarray(up,float)
        d=np.gradient(A,axis=0) 
        if close: d[0]=d[-1]=A[1]-A[-2]
        d=unit(d); side=unit(np.cross(d,up)); u2=np.cross(side,d)
        # mitre
        k=np.ones(len(A))
        for i in range(1,len(A)-1):
            a=unit(A[i]-A[i-1]); k[i]=1/max(.35,abs(a@d[i]))
        ring=[A+side*(p[0]*k)[:,None]+u2*p[1] for p in prof]; ring.append(ring[0])
        area=sum(prof[i][0]*prof[(i+1)%len(prof)][1]-prof[(i+1)%len(prof)][0]*prof[i][1] for i in range(len(prof)))
        if smooth:
            G=np.stack(ring,0); s.grid(G if area<0 else G[::-1],mat,lm,True)
        else:
            for a,b in zip(ring[:-1],ring[1:]):
                G=np.stack([a,b],0)
                if area>0: G=G[::-1]
                s.grid(G,mat,lm)
        if cap and not close:
            for i,sg in ((0,-1),(-1,1)):
                P=np.array([q[i] for q in ring[:-1]]); T=earcut.triangulate_float64(prof,np.array([len(prof)],np.uint32)).reshape(-1,3).astype(int)
                nn=d[i]*sg
                if len(T) and np.cross(P[T[0,1]]-P[T[0,0]],P[T[0,2]]-P[T[0,0]])@nn<0: T=T[:, ::-1]
                lo=prof.min(0); sz=np.maximum(prof.max(0)-lo,1e-4)
                s.patch(P,np.tile(nn,(len(P),1)),T,prof,(prof-lo)/sz,sz,mat,lm)
    # ---- soft things
    def cushion(s, w,h,d, mat, x=0,y=0,z=0, r=0, m=None, puff=.5, e=4.0, n=14, lm=None, crease=0, seed=0):
        """upholstered block: superellipsoid with soft edges and a slight crown"""
        rng=np.random.default_rng(seed+int(abs(w*1000)))
        a=np.linspace(0,TAU,4*n+1); b=np.linspace(-math.pi/2,math.pi/2,n+1)
        f=lambda t,p: np.sign(t)*np.abs(t)**(2/p)
        ca,sa=f(np.cos(a),e),f(np.sin(a),e); ev=2+ (e-2)*(1-puff); cb,sb=f(np.cos(b),ev+.6),f(np.sin(b),ev)
        G=np.stack([np.outer(ca,cb)*w/2,np.tile(sb*h/2,(len(a),1)),-np.outer(sa,cb)*d/2],-1)
        R=np.sqrt((G[...,0]/(w/2))**2+(G[...,2]/(d/2))**2)
        G[...,1]*=1-.18*puff*np.clip(R,0,1)**2
        if crease:
            ph=rng.random(6)*TAU
            q=np.sin(G[...,0]*9/w*2+ph[0]+2*np.sin(G[...,2]*5/d+ph[1]))*np.sin(G[...,2]*7/d+ph[2]+1.5*np.sin(G[...,0]*6/w+ph[3]))
            G[...,1]+=crease*q*(1-R**2).clip(0,1)*np.sign(G[...,1])
        G[...,1]+=h/2
        with s.at(x,y,z,r,m):
            # one chart, laid flat: top and bottom halves side by side keep texels even
            half=n//2; s.grid(G[:, half:],mat,lm,True,N=s._gn(G)[:, half:],uvs=G[:, half:][...,[0,2]]); s.grid(G[:, :half+1],mat,(lm if lm is not None else s.lm)*.6,True,N=s._gn(G)[:, :half+1],uvs=G[:, :half+1][...,[0,2]])
    def _gn(s,G):
        E=np.concatenate([G[-2:-1],G,G[1:2]],0); du=E[2:]-E[:-2]; dv=np.gradient(G,axis=1); N=np.cross(du,dv)
        N[:,0]=N[:,1].mean(0); N[:,-1]=N[:,-2].mean(0); return unit(N)
    def pillow(s, w,h,d, mat, x=0,y=0,z=0, r=0, m=None, n=18, lm=None, seed=0, wrinkle=.006):
        """scatter cushion / bed pillow: pinched corners, seam round the edge"""
        rng=np.random.default_rng(seed*7+int(w*1000)); u=np.linspace(-1,1,n+1); U,W=np.meshgrid(u,u,indexing='ij')
        edge=((1-np.abs(U)**2.6)*(1-np.abs(W)**2.6)).clip(0,1); T=edge**.42*h/2
        ph=rng.random(8)*TAU
        wr=np.sin(U*7+ph[0]+2.4*np.sin(W*3+ph[1]))*.5+np.sin(W*9+ph[2]+2*np.sin(U*4+ph[3]))*.35+np.sin((U+W)*11+ph[4])*.2
        T=T+wr*wrinkle*edge**.5
        pin=1-.10*(1-np.abs(W)**2)*np.abs(U)**6*0-.07*(np.cos(W*math.pi/2))*np.abs(U)**4; pin2=1-.07*(np.cos(U*math.pi/2))*np.abs(W)**4
        X=U*w/2*pin; Z=W*d/2*pin2
        with s.at(x,y,z,r,m):
            top=np.stack([X,h/2+T,Z],-1); bot=np.stack([X,h/2-T,Z],-1); uv=np.stack([X,Z],-1)
            s.grid(top.transpose(1,0,2),mat,lm,uvs=uv.transpose(1,0,2)); s.grid(bot,mat,(lm if lm is not None else s.lm)*.6,uvs=uv)
    def curtain(s, w,h, mat, x=0,y=0,z=0, r=0, folds=None, depth=.07, lm=None, seed=0, n=None, both=True, gather=0):
        """pleated curtain hanging in the local x direction"""
        rng=np.random.default_rng(seed+3); folds=folds or max(3,int(w/.13)); n=n or folds*8; t=np.linspace(0,1,n+1); v=np.linspace(0,1,9)
        ph=np.cumsum(1+.35*rng.standard_normal(n+1)/3); ph=(ph-ph[0])/(ph[-1]-ph[0])*folds*TAU
        amp=1+.3*np.sin(t*17+rng.random()*6)
        G=np.zeros((n+1,9,3))
        for j,vv in enumerate(v):
            k=(1-.45*vv**3)*depth/2; sway=.012*np.sin(t*9+vv*2)*(1-vv)
            G[:,j]=np.stack([(t-.5)*w+.018*np.sin(2*ph)*(1-vv*.5),np.full(n+1,vv*h),np.sin(ph+.25*np.sin(vv*3))*k*amp+sway],-1)
        with s.at(x,y,z,r):
            N=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
            s.grid(G+N*.0025 if both else G,mat,lm); s.P[-1]['calm']=(.7,n+1,9)
            if both: s.grid((G-N*.0025)[::-1],mat,lm); s.P[-1]['calm']=(.7,n+1,9)   # the other face, with its own light
    # ---- repeated props
    @contextmanager
    def proto(s,name):
        """model something once; place it many times with inst(). Built around the origin."""
        keep=s.P,s.M,s.node; s.P=[];s.M=[np.eye(4)];s.node=name
        try: yield s
        finally: s.protos[name]=s.P; s.P,s.M,s.node=keep; s.insts.setdefault(name,[])
    def inst(s,name,x=0,y=0,z=0,r=0,k=1.0):
        s.insts[name].append(s.M[-1]@tr(x,y,z)@ry(r)@sc(k))
    def stamp(s,name,x=0,y=0,z=0,r=0,k=1.0,m=None,lm=1.0):
        """copy a proto's patches into the room itself"""
        T=s.M[-1]@tr(x,y,z)@ry(r)@sc(k)
        if m is not None: T=T@m
        Ni=np.linalg.inv(T[:3,:3]).T
        for p in s.protos[name]:
            q=dict(p); q['P']=p['P']@T[:3,:3].T+T[:3,3]; q['N']=unit(p['N']@Ni.T); q['node']=s.node; q['w']=p['w']*k;q['h']=p['h']*k; q['lm']=p['lm']*lm; s.P.append(q)
    def tris(s): return sum(len(p['T']) for p in s.P)+sum(sum(len(p['T']) for p in s.protos[k])*len(v) for k,v in s.insts.items())

# ------------------------------------------------------------- light-map packing
def pack(patches, size, density, pad=2, minpx=2):
    """shelf packing of rectangles; lowers the density until everything fits. returns density used"""
    def attempt(den):
        R=[]
        for i,p in enumerate(patches):
            w=max(minpx,int(math.ceil(p['w']*den*p['lm']))); h=max(minpx,int(math.ceil(p['h']*den*p['lm'])))
            w=min(w,size-2*pad);h=min(h,size-2*pad)
            rot=h>w; R.append((max(w,h),min(w,h),rot,i))
        R.sort(key=lambda r:(-r[1],-r[0])); y=0; out={}; shelves=[]
        for w,h,rot,i in R:
            ok=False
            for sh in shelves:
                if sh[2]+w+2*pad<=size and h+2*pad<=sh[1]:
                    out[i]=(sh[2]+pad,sh[0]+pad,w,h,rot); sh[2]+=w+2*pad; ok=True; break
            if not ok:
                if y+h+2*pad>size: return None
                shelves.append([y,h+2*pad,w+2*pad]); out[i]=(pad,y+pad,w,h,rot); y+=h+2*pad
        return out
    d=density; o=attempt(d)
    while o is None: d*=.955; o=attempt(d)
    if d==density:
        while True:
            t=attempt(d*1.04)
            if t is None: break
            d*=1.04;o=t
    for i,p in enumerate(patches):
        x,y,w,h,rot=o[i]; l=p['l']; l=l[:, ::-1] if rot else l
        # keep half a texel inside the chart
        p['uv2']=(np.array([x+.5,y+.5])+l*np.array([w-1,h-1]))/size
    return d

# ------------------------------------------------------------- GLB writer
def write_glb(path, nodes, mats):
    """nodes: {name:{mat:dict(P,N,uv,uv2?,C?,T)}}"""
    buf=bytearray(); views=[];acc=[];meshes=[];ns=[];ml=sorted({m for n in nodes.values() for m in n})
    def add(a,target,typ,ct,mm=False):
        while len(buf)%4: buf.append(0)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=target)); buf.extend(a.tobytes())
        d=dict(bufferView=len(views)-1,componentType=ct,count=len(a) if typ!='SCALAR' else a.size,type=typ)
        if mm: d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        acc.append(d); return len(acc)-1
    for name,g in nodes.items():
        pr=[]
        for m,d in g.items():
            at=dict(POSITION=add(d['P'].astype('<f4'),34962,'VEC3',5126,True),NORMAL=add(d['N'].astype('<f4'),34962,'VEC3',5126),TEXCOORD_0=add(d['uv'].astype('<f4'),34962,'VEC2',5126))
            if d.get('uv2') is not None: at['TEXCOORD_1']=add(d['uv2'].astype('<f4'),34962,'VEC2',5126)
            if d.get('C') is not None: at['COLOR_0']=add(np.clip(d['C']*255,0,255).astype('u1'),34962,'VEC4',5121); acc[-1]['normalized']=True
            pr.append(dict(attributes=at,indices=add(d['T'].astype('<u4').reshape(-1),34963,'SCALAR',5125),material=ml.index(m)))
        meshes.append(dict(name=name,primitives=pr)); ns.append(dict(name=name,mesh=len(meshes)-1))
    mj=[dict(name=m,pbrMetallicRoughness=dict(baseColorFactor=list(mats.get(m,{}).get('c',(.8,.8,.8)))+[1],roughnessFactor=mats.get(m,{}).get('r',.6),metallicFactor=mats.get(m,{}).get('m',0))) for m in ml]
    j=json.dumps(dict(asset=dict(version='2.0',generator='marisande kit'),scene=0,scenes=[dict(nodes=list(range(len(ns))))],nodes=ns,meshes=meshes,materials=mj,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))])).encode()
    while len(j)%4: j+=b' '
    while len(buf)%4: buf.append(0)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))); f.write(struct.pack('<II',len(j),0x4E4F534A)+j); f.write(struct.pack('<II',len(buf),0x004E4942)+bytes(buf))

def merge(patches):
    """group patches into nodes and materials"""
    g={}
    for p in patches: g.setdefault(p['node'],{}).setdefault(p['mat'],[]).append(p)
    out={}
    for n,ms in g.items():
        out[n]={}
        for m,ps in ms.items():
            o=0;T=[]
            for p in ps: T.append(p['T']+o); o+=len(p['P'])
            out[n][m]=dict(P=np.concatenate([p['P'] for p in ps]),N=np.concatenate([p['N'] for p in ps]),uv=np.concatenate([p['uv'] for p in ps]),
                uv2=np.concatenate([p['uv2'] for p in ps]) if 'uv2' in ps[0] else None, C=np.concatenate([p['C'] for p in ps]) if 'C' in ps[0] else None, T=np.concatenate(T))
    return out
