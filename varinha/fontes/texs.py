import sys;from PIL import Image
import os;D=os.path.dirname(os.path.abspath(__file__))+'/../mundos/'
for t in sys.argv[1:]:
    if t=='marble_01':
        import numpy as np;from PIL import ImageFilter
        g=np.asarray(Image.open(f'tex/{t}_diff.jpg').convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255;dx=(np.roll(g,-1,1)-np.roll(g,1,1))*5;dy=(np.roll(g,-1,0)-np.roll(g,1,0))*5;n=np.stack([-dx,dy,np.ones_like(g)],2);n/=np.linalg.norm(n,axis=2)[...,None];Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(f'tex/{t}_nor.jpg',quality=95)
    for s,q in (('diff',84),('nor',82)): Image.open(f'tex/{t}_{s}.jpg').convert('RGB').save(f'{D}{t}_{s}.webp',quality=q,method=5)
