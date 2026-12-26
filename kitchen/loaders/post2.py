"""as post.py for the cake: black shadow pixels fade out in an ellipse under the stand, object edges stay crisp"""
import numpy as np,io;from PIL import Image
D='/home/user/charmaine-cake/site/assets/loaders/cut/';y,x=np.mgrid[:720,:720];d=np.sqrt(((x-352)/364)**2+((y-545)/172)**2);t=np.clip((1-d)/.42,0,1);t=t*t*(3-2*t)
tot=0
for i in range(18):
    a=np.asarray(Image.open(f'out/g{i:02d}.png').convert('RGBA')).astype(float);al=a[...,3]/255;lum=a[...,:3].max(-1)/255
    sh=np.clip(1-lum/.10,0,1)*(al<.93);al=al*(1-sh+sh*t);al[al<.008]=0;a[...,3]=al*255;a[al==0]=0
    im=Image.fromarray((a+.5).clip(0,255).astype(np.uint8))
    for q in (90,87,84,80,76):
        b=io.BytesIO();im.save(b,'WEBP',quality=q,method=6,alpha_quality=85)
        if b.tell()<59000:break
    open(D+f'{i:02d}.webp','wb').write(b.getvalue());tot+=b.tell();print(i,q,b.tell())
print(tot)
