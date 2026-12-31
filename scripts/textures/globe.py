"""Distance-to-coast maps from Natural Earth (public domain). A distance map stays sharp at any zoom."""
import json, numpy as np, sys, os
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
Image.MAX_IMAGE_PIXELS=None; src=sys.argv[1]; here=os.path.dirname(os.path.abspath(__file__)); out=here+'/../../public/t'
def rings(f):
    for ft in json.load(open(f'{src}/{f}.json'))['features']:
        g=ft['geometry']; 
        if not g: continue
        for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']): yield p
def sdf(files,box,w,h,rng,ss=3):
    W,H=w*ss,h*ss; im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); a,b,c,e=box; T=lambda r:[((x-a)/(c-a)*W,(e-y)/(e-b)*H) for x,y,*_ in r]
    for f in files:
        for p in rings(f):
            xs=[q[0] for q in p[0]];ys=[q[1] for q in p[0]]
            if max(xs)<a or min(xs)>c or max(ys)<b or min(ys)>e: continue
            d.polygon(T(p[0]),fill=255)
            for hole in p[1:]: d.polygon(T(hole),fill=0)
    m=np.asarray(im)>127; s=edt(m)-edt(~m); s=s.reshape(h,ss,w,ss).mean((1,3))/ss; return s
s=sdf(['ne_50m_land'],(-180,-90,180,90),4096,2048,24,2); Image.fromarray((np.clip(s/48+.5,0,1)*255+.5).astype(np.uint8)).save(out+'/globe-w.webp',quality=92,method=6)
B=dict(gulf=(47.5,21.5,59.5,30.5),mediterranean=(8,33,30,45.5),fjords=(2,58.6,10.4,64))
for k,b in B.items():
    h=1024; w=1024; s=sdf(['ne_10m_land','ne_10m_minor_islands'],b,w,h,24,4); Image.fromarray((np.clip(s/32+.5,0,1)*255+.5).astype(np.uint8)).save(f'{out}/globe-{k}.webp',quality=94,method=6)
r=np.random.default_rng(3); S=1024; f=np.fft.fftfreq(S)*S; k=np.hypot(*np.meshgrid(f,f)); n=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((S,S)))*np.where(k>0,1/np.maximum(k,3)**1.35,0))); n=(n-n.mean())/n.std(); gx=(np.roll(n,-1,1)-np.roll(n,1,1)); gy=(np.roll(n,-1,0)-np.roll(n,1,0)); Image.fromarray((np.clip(.5+gx*.55+gy*.4,0,1)*255).astype(np.uint8)).save(out+'/relief.webp',quality=80,method=6)
print({x:os.path.getsize(out+'/'+x)//1024 for x in os.listdir(out) if x.startswith('globe')})
