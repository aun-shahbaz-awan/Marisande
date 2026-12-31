"""Four pictures for the walls: seas and wings in the ship's paint colours. Original, generated here."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
here=os.path.dirname(os.path.abspath(__file__)); out=here+'/../../public/t'
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float); W,H=1024,512; r=np.random.default_rng(4)
def paper(c): n=gaussian_filter(r.standard_normal((H,W)),.8)*3+gaussian_filter(r.standard_normal((H,W)),12)*22; return np.clip(np.ones((H,W,3))*hx(c)+n[...,None],0,255)
def blend(a,m,c): return a*(1-m[...,None])+hx(c)*m[...,None]
y,x=np.mgrid[0:H,0:W]; dry=np.clip(gaussian_filter(r.standard_normal((H,W)),(1,9))*4.5+.86,.35,1)
# 1 layered horizon
a=paper('#ded6c2')
for i,(c,y0) in enumerate((('#c9b48a',250),('#7fa39a',300),('#2f635a',350),('#123c38',415))):
    e=y0+18*np.sin(x/W*6.28*(1.2+i*.5)+i)+gaussian_filter(r.standard_normal(W),30)*60; a=blend(a,np.clip((y-e)/2.5,0,1)*dry,c)
a=blend(a,np.clip((58-np.hypot(x-700,y-165))/2,0,1)*dry,'#c9803a'); A=[a]
# 2 vertical study
a=paper('#e4ddcb')
for i in range(26):
    cx=60+i*36; h=140+150*abs(np.sin(i*.42+.6)); m=np.clip((12-abs(x-cx-6*np.sin(y/60+i)))/2,0,1)*np.clip((y-(256-h/2))/3,0,1)*np.clip(((256+h/2)-y)/3,0,1)*dry; a=blend(a,m,['#1f4a44','#3f7a6e','#c98f45','#8f4430'][(i*7)%4 if i%5 else 2])
A.append(a)
# 3 gull wings
a=paper('#d6d5c8'); im=Image.new('L',(W,H)); im2=Image.new('L',(W,H)); d=ImageDraw.Draw(im); d2=ImageDraw.Draw(im2)
for cx,cy,s in ((250,260,2.7),(560,170,1.7),(780,300,2.2),(660,400,1.1),(430,400,1.2),(880,120,1.0)):
    p=lambda q:[(cx+(q[i]-50)*s,cy+(q[i+1]-33)*s) for i in(0,2,4)]
    for t in ([0,66,25,0,31,40],[100,66,75,0,69,40]): d.polygon(p(t),fill=255)
    for t in ([25,0,31,40,50,66],[75,0,69,40,50,66]): d2.polygon(p(t),fill=255)
f=lambda i:gaussian_filter(np.asarray(i)/255.,.8)*dry; a=blend(a,f(im),'#17403b'); a=blend(a,f(im2),'#b9782e'); A.append(a)
# 4 depth lines
a=paper('#17403c'); g=gaussian_filter(r.standard_normal((H,W)),52); g=(g-g.min())/(g.max()-g.min()); l=np.abs((g*16)%1-.5); a=blend(a,np.clip((.045-l)*42,0,1)*.9,'#d9c391'); a=blend(a,np.clip((g-.80)*60,0,1)*.9*dry,'#c98f45'); A.append(a)
S=Image.new('RGB',(W*4,H))
for i,q in enumerate(A): S.paste(Image.fromarray(np.clip(q,0,255).astype(np.uint8)),(i*W,0))
S.save(out+'/art.webp',quality=84,method=6); S.resize((2048,256)).save('/tmp/art.jpg'); print('art',os.path.getsize(out+'/art.webp')//1024,'KB')
