import numpy as np, subprocess, sys, os
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(here,'../../public/t'); os.makedirs(out,exist_ok=True)
subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp',here+'/clouds.c','-lm','-o','/tmp/clouds'])
for k in sys.argv[1:] or ['home','gulf','med','north']:
    subprocess.check_call(['/tmp/clouds',k,'/tmp/c.raw']); a=np.fromfile('/tmp/c.raw',np.float32).reshape(512,2048,8)
    al=a[...,6:7]; 
    # spread the light outwards from the clouds so edges do not pick up grey
    L=a[...,:6]*1.0; w=np.clip(al,0,1)**1.5+1e-4; 
    from scipy.ndimage import gaussian_filter
    B=np.stack([gaussian_filter(L[...,i]*w[...,0],3,mode=('nearest','wrap'))/gaussian_filter(w[...,0],3,mode=('nearest','wrap')) for i in range(6)],-1); m=np.clip(al*3,0,1); L=L*m+B*(1-m)
    e=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)[::-1]
    dist=gaussian_filter(a[...,7]*w[...,0],4)/gaussian_filter(w[...,0],4)
    # eight grey pictures, one above the other; the site packs them into two textures when it loads them
    ch=[L[...,i] for i in range(6)]+[al[...,0],dist]; Image.fromarray(np.concatenate([e(c) for c in ch],0)).save(f'{out}/cloud-{k}.webp',quality=84,method=6)
    print(k,'cover',round(float(al.mean()),3),os.path.getsize(f'{out}/cloud-{k}.webp')//1024,'KB')
