from stage import *
t=time.time(); S=Stage(); print('build',time.time()-t, 'scale',S.scale,len(S.all))
print([ (len(a['pearls'])) for a in S.arms], len(S.dots), len(S.rope[0].P), S.top.V.shape, S.navy.V.shape, S.ring.V.shape)
for sg,uv,p in ((1,S.uv,S.top),(-1,S.uvb,S.bot)):
    X,Y,Z,k=pillow(*uv,sg); 
    if sg>0: Z=Z+seams(*uv,k,lambda w,i,v:np.ones(i.shape))
    print(np.abs(np.dstack([X,Y,Z]).reshape(-1,3)-p.V).max())
    globals()['T' if sg>0 else 'B']=(X,Y,Z)
print('vol',volume(T,B)); print(S.rope[0].P[[0,50,-1]],S.navy.V.max(0))
t=time.time(); shoot(WORK+'/end.png'); print('full',time.time()-t); S.icing(S.h0); t=time.time(); shoot(WORK+'/flat.png'); print(time.time()-t)
