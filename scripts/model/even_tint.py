"""quiet the colour noise that 8-bit light maps show in dark corners: brightness stays, tint is evened out where there is little light"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
src,dst=sys.argv[1:3]; im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255; Y=im@np.array([.2126,.7152,.0722],np.float32); M=(Y>.02).astype(np.float32); C=im/np.maximum(Y,1e-3)[...,None]
W=M*np.clip(Y,0,1)**2; avg=(C*W[...,None]).sum((0,1))/W.sum(); r=5.; w=G(W,r)+1e-5; S=np.stack([G(C[...,i]*W,r)/w for i in range(3)],-1); t=np.clip((Y-.60)/.35,0,1); t=(t*t*(3-2*t))[...,None]; K=avg*(1-t)+S*t; K/= (K@np.array([.2126,.7152,.0722],np.float32))[...,None]
rb=2.; Yb=G(Y*M,rb)/(G(M,rb)+1e-5); q=np.clip((Y-.45)/.3,0,1); q=q*q*(3-2*q); Y=np.where(M>0,Yb*(1-q)+Y*q,Y); o=np.where(M[...,None]>0,K*Y[...,None],im); Image.fromarray((o.clip(0,1)*255+.5).astype(np.uint8)).save(dst,quality=98,method=6,use_sharp_yuv=True); print('average tint',avg.round(3))
