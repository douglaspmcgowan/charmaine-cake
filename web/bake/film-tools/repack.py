import sys,json; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from make_film import *
for name in sys.argv[1:]:
    q=json.load(open(f'{WORK}/{name}.json')); meta={k:q[k] for k in q if k not in('file','w','h','fps','seconds','layout','shadow','premultiplied')}; n=round(q['seconds']*q['fps']); pack(name,n,lambda i:f'{WORK}/{name}/{i:03d}.png',q['fps'],meta)
