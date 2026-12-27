import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from make_film import *; import make_recipe as R, collections
# schedules only, no drawing: what is a body, does anything look wrong
t0=time.time()
class F: pass
for id in sys.argv[1:]:
    try:
        t=time.time(); kit.reset(int(id)+1); render.ALL[id][0](); c=R.Cake(id,F()); k=collections.Counter(x.kind for x in c.A); late=[x for x in c.A if x.t>c.N-3]; first=min(x.t for x in c.main)
        def busy(i): return sum(x.t==i for x in c.A if x.kind!='board')
        gaps=[i for i in range(1,c.N-3) if not any(x.t<=i<=x.t+1 for x in c.A)]
        print(id,round(time.time()-t,1),'s',dict(k),'main',[(x.name,x.kind[0],round(x.size,1),x.t) for x in c.main],'start',round(c.start,1),'late',len(late),'gaps',gaps,flush=True)
    except Exception as e:
        import traceback; print(id,'FAILED',traceback.format_exc()[-420:],flush=True)
