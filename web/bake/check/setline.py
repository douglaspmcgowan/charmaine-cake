# setline.py OUT STYLE INK CAP_PX TEXT...: set lines from the alphabet as the site will
import sys, json, numpy as np; from PIL import Image
R=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../assets/words/'; out,st,ink,cp,*L=sys.argv[1:]; J=json.load(open(R+'alphabet.json'))[st]; d=J[ink]; a=np.asarray(Image.open(R+d['file']).convert('RGB'),float)/255; W,H=d['px']; sh=np.asarray(Image.fromarray((a[2*H:,:W//2]*255).astype(np.uint8)).resize((W,H),2),float)[...,1:2]/255*1.25; sh=sh**np.array([d['tint'][0],1,d['tint'][1]]); z=d['cap']*d['u']/120; rows=[]
for l in L:
    x=40; put=[]; used={}; last=None; gap=False
    for c in l.upper():
        if c==' ': gap=True; continue
        if last: x+=J['pairs'][last][' ' if gap else c]*z
        gap=False; g=d['glyphs'][c]; k=used.get(c,0); used[c]=k+1; put.append((x,g[k%len(g)])); last=c
    w=int(x+140); h=int(d['cap']*d['u']*1.9); base=int(d['cap']*d['u']*1.4); im=np.ones((h,w,3))*np.array([240,160,176])/255
    for ps in (0,1):
        for x,(bx,by,bw,bh,ox,oy,_) in put:
            X,Y=int(round(x-ox)),int(round(base-oy)); y0=max(0,-Y); x0=max(0,-X); t=im[Y+y0:Y+bh,X+x0:X+bw]; s=np.s_[by+y0:by+y0+t.shape[0],bx+x0:bx+x0+t.shape[1]]
            if ps==0: t*=sh[s]
            else: k=a[H:2*H][s][...,:1]; t[:]=t*(1-k)+a[:H][s]*k
    im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); f=float(cp)/(d['cap']*d['u']); rows.append(im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS))
o=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),(240,160,176)); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height
o.save(out)
