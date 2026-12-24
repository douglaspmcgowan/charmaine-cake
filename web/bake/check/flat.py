import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../experiments/c'); import hands, numpy as np; from PIL import Image
out,hand,size,*L=sys.argv[1:]; size=float(size); dy=size*1.55; top=len(L)*dy/2+.1
if hand=='cut':
    P=[]
    for i,l in enumerate(L): P+=hands.cut(l,0,top-.1-dy*(i+.5),None,i,size)
    D,_=hands.cut_mask(P,-2.3,2.3,-top,top,.004,3); Image.fromarray(np.where(D[::-1,:,None]>0,(255,247,232),(238,159,174)).astype(np.uint8)).save(out)
else:
    t=[]
    for i,l in enumerate(L): t+=hands.write(hand,l,0,top-.1-dy*(i+.5),size=size/1.2,seed=i)
    hands.look(t,out,w=1150,y0=-top,y1=top,span=4.6)
