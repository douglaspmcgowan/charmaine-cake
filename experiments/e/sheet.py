import sys; from PIL import Image
o,*f=sys.argv[1:]; i=[Image.open(x) for x in f]; W=Image.new('RGB',(sum(x.width for x in i),max(x.height for x in i))); a=0
for x in i: W.paste(x,(a,0)); a+=x.width
W.save(o)
