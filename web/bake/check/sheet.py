import sys; from PIL import Image
S=__import__('os').environ['EXP_WORK']+'/letters-'; st=sys.argv[1]; F=list(map(int,sys.argv[2].split(','))); y0,y1=map(int,(sys.argv[3] if len(sys.argv)>3 else '60,240').split(','))
o=Image.new('RGB',(790,(y1-y0+4)*((len(F)+1)//2)))
for j,i in enumerate(F): o.paste(Image.open(f'{S}{st}/{i:03d}.png').convert('RGB').crop((0,y0,390,y1)),(j%2*400,j//2*(y1-y0+4)))
o.save(S+'t.png')
