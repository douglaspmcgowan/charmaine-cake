
import numpy as np,sys;from PIL import Image
D='/home/user/charmaine-cake/site/assets/loaders/'
def go(n,k,right,bottom,left=0):
    a=np.asarray(Image.open(f'out/{n}.png').convert('RGBA')).astype(float);h,w=a.shape[:2];y,x=np.mgrid[:h,:w];a[...,:3]*=1.1 if n=='shells' else 1;al=a[...,3]/255;sh=np.clip(1-a[...,:3].max(-1)/255/.10,0,1)*(al<.93);s=lambda d,m:(lambda t:t*t*(3-2*t))(np.clip(d/m,0,1)) if m else 1
    al=al*(1-sh+sh*k*s(w-1-x,right)*s(h-1-y,bottom)*s(x,left));al[al<.008]=0;a[...,3]=al*255;a[al==0]=0;Image.fromarray((a+.5).clip(0,255).astype(np.uint8)).save(D+n+'.webp',quality=90,method=6,alpha_quality=90)
for z in sys.argv[1:]: go(*{'nozzle':('nozzle',.55,75,60),'shells':('shells',.75,0,26)}[z])
