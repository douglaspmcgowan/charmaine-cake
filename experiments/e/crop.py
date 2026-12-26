import sys; from PIL import Image
o,z,*f=sys.argv[1:]; out=[]
for a in f: n,b=a.split('@'); x0,y0,x1,y1=map(int,b.split(',')); i=Image.open(n).convert('RGB').crop((x0,y0,x1,y1)); out.append(i.resize((int(i.width*float(z)),int(i.height*float(z))),3))
W=Image.new('RGB',(sum(x.width for x in out)+6*len(out),max(x.height for x in out))); a=0
for x in out: W.paste(x,(a,0)); a+=x.width+6
W.save(o)
