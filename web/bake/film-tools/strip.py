import sys,os; from PIL import Image; import glob
# strip.py NAME cols width [frames]
n,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); d=os.environ['EXP_WORK']; fs=sorted(glob.glob(f'{d}/{n}/???.png'))
if len(sys.argv)>4: k=sys.argv[4].split(','); fs=[f for f in fs if str(int(os.path.basename(f)[:3])) in k]
ims=[]
for f in fs: a=Image.open(f).convert('RGBA'); b=Image.new('RGBA',a.size,'#ee9fae'); b.alpha_composite(a); ims.append(b.convert('RGB').resize((w,round(a.height*w/a.width)),Image.LANCZOS))
h=ims[0].height; o=Image.new('RGB',(c*w,-(-len(ims)//c)*h),'white'); [o.paste(i,(j%c*w,j//c*h)) for j,i in enumerate(ims)]; o.save(f'{d}/s-{n}.png'); print(o.size)
