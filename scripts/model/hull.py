"""Shape of the ship: every other script asks this file where the hull and deck edges are."""
import json, math, numpy as np, os
PLAN=json.load(open(os.path.join(os.path.dirname(__file__),'../../src/lib/ship-plan.json')))
D={d['n']:d for d in PLAN['decks']}
B=15.0; XA,XF=-62.0,60.0
def lerp(a,b,t): return a+(b-a)*t
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def stem(y): y=np.asarray(y,float); return np.where(y>=0,97+13.0*(np.clip(y,0,13)/12)**1.2,97-.25*np.abs(y))
def stern(y): y=np.asarray(y,float); return np.where(y>=1.6,-101.4-.10*(y-1.6),-101.4+(1.6-y)*1.5)
def hb(x,y):
    """half breadth of the hull"""
    x=np.asarray(x,float); y=np.asarray(y,float); xb=stem(y); xs=stern(y); t=np.clip(y/11.2,0,1)
    f=np.clip((xb-x)/lerp(66,45,t),0,1); fwd=np.sin(np.pi/2*f)**lerp(1.02,.60,t)
    g=np.clip((x-xs)/46,0,1); wt=lerp(.74,.87,t); aft=wt+(1-wt)*np.sin(np.pi/2*g)**.85
    r=B*fwd*aft; d=np.clip(x-xs,0,3.4); r=r-(3.4-np.sqrt(np.clip(3.4**2-(3.4-d)**2,0,None)))
    b=np.clip((-4.2-y)/2.8,0,1); return np.maximum(r*np.sqrt(1-b*b*.97),0)
def ytop(x):
    """top edge of the hull plating: low along the promenade, sweeping up to bow and stern"""
    x=np.asarray(x,float); return 8.7+3.1*sst(XF-2,XF+17,x)+.9*sst(80,110,x)+2.5*sst(XA+4,XA-9,x)
FRONT=lambda y: np.interp(y,[7.6,11.2,14.1,17,19.9,22.8,26.4,29.6],[74.5,73,71.7,70.2,68.4,66.2,61.5,58.5])
AFT={6:-79.5,7:-78.6,8:-77.6,9:-76.6,10:-74,11:-44}
def side(d,n=22,y=None,z=15.0,x0=57,aft=None,front=None):
    """outline of a superstructure deck, starting port aft, going forward, round the front and back. closed polygon"""
    F=float(FRONT(D[d]['y'] if y is None else y)) if front is None else front; a=np.linspace(0,math.pi/2,n); e=2.55
    x=x0+(F-x0)*np.sin(a)**(2/e); w=z*np.cos(a)**(2/e)
    A=AFT[d] if aft is None else aft
    p=[(A,-z)]+[(float(u),-float(v)) for u,v in zip(x,w)]; q=[(float(u),float(v)) for u,v in zip(x[::-1],w[::-1])][1:]+[(A,z)]
    return np.array(p+q)
def hull_outline(y,inset=0,x0=-101.3,x1=109.0,n=90):
    x=np.linspace(max(x0,float(stern(y))+.02),min(x1,float(stem(y))-.05),n); w=np.maximum(hb(x,y)-inset,.02)
    return np.concatenate([np.stack([x,-w],-1),np.stack([x,w],-1)[::-1]])
