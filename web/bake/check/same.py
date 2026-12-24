import sys, importlib.util, numpy as np; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../experiments/c'); import hands as N
sp=importlib.util.spec_from_file_location('old',sys.argv[1]); O=importlib.util.module_from_spec(sp); sp.loader.exec_module(O)
for h in O.HANDS:
    for l in list(O.HANDS[h]['lines']):
        a,b=O.write(h,l,0,0,2,seed=3),N.write(h,l,0,0,2,seed=3); assert all(np.array_equal(x['xy'],y['xy']) and np.array_equal(x['r'],y['r']) for x,y in zip(a,b)),(h,l)
for l in O.CUT['lines']: assert all(np.array_equal(p,q) for x,y in zip(O.cut(l,0,0,2),N.cut(l,0,0,2)) for p,q in zip(x,y))
print('hand-set lines unchanged')
