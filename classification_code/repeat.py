"""Exact repeated, nested linear SVM with duplicate patterns compressed within class."""
from prepare import *
import ctypes as ct
from concurrent.futures import ProcessPoolExecutor,as_completed
lib=ct.CDLL(str(base/'path11.dll'))
lib.path.argtypes=[ct.c_int]*3+[ct.c_void_p]*5+[ct.c_int]
folds=np.fromfile(base/'input/folds.bin',np.uint8).reshape(1000,1000)
out=base/'runs'
cols={'M1':[0],'M2':list(range(1,17)),'M3':list(range(17)),
      'streak':[j for j in range(17) if j!=1],
      'delay':[j for j in range(17) if j not in (2,3)],
      'late':[j for j in range(17) if j!=4],'feedback':list(range(5))}
cache={}
def compress(t,m):
    k=len(t)-1
    x=np.ascontiguousarray(data(t)[:,cols[m]])
    y=np.repeat(np.tile(np.arange(k,dtype=np.int32),1000),10)
    _,first,ids=np.unique(np.column_stack((y,x)).view('V'+str(8*(x.shape[1]+1))).ravel(),return_index=True,return_inverse=True)
    raw=x[first]
    return k,y,np.nan_to_num(raw),np.isfinite(raw).astype(float),ids.astype('int32'),y[first]
def score(raw,ok,cls,count,test,k,choice=-1):
    seen=(count@ok).clip(1)
    mu=(count@raw)/seen
    z=raw-mu*ok
    sd=np.sqrt((count@(z*z))/seen)
    z=np.column_stack((z/np.where(sd>1e-9,sd,1),np.ones(len(z))))
    use=count>0
    mult=np.sqrt(count[use])
    a=z[use]*mult[:,None]; y=cls[use]
    S=a.T@a
    W=np.empty((1 if k==2 else k,11 if choice<0 else 1,a.shape[1]))
    status=lib.path(len(a),a.shape[1],k,a.ctypes.data,y.ctypes.data,S.ctypes.data,W.ctypes.data,mult.ctypes.data,choice)
    if status:
        # The reference Newton solver works on uncompressed rows if a path stalls.
        from fallback import solve
        print('fallback',status,len(a),choice,flush=True)
        A=z[use].repeat(count[use],axis=0)
        for j in range(len(W)):
            v=np.zeros(A.shape[1])
            for l,c in enumerate(grid if choice<0 else [grid[choice]]):
                v=solve(A,2.*(y.repeat(count[use])==(1 if k==2 else j))-1,c,v)
                W[j,l]=v
    scores=(W.reshape(-1,W.shape[-1])@z[test].T).reshape(len(W),W.shape[1],-1)
    p=(scores[0]>1e-11) if k==2 else (scores>=scores.max(0)-1e-11).argmax(0)
    return p,scores
def roc(y,s,k,acc):
    # The number of negatives is constant within a task. The full integer
    # false-positive grid preserves all knots, including vertical jumps.
    areas=[]
    gridx=np.arange((k-1)*1000+1)
    for a,value in enumerate(s):
        ix=np.argsort(-value,kind='stable')
        target=(y[ix]==(1 if k==2 else a))
        v=value[ix]
        ends=np.r_[np.flatnonzero(v[1:]!=v[:-1])+1,len(v)]
        tp=np.r_[0,target.cumsum()[ends-1]]
        fp=np.r_[0,ends]-tp
        x=fp[np.r_[True,fp[1:]!=fp[:-1]]]
        hi=np.interp(gridx,fp,tp)
        lo=hi.copy()
        lo[x]=tp[np.r_[True,fp[1:]!=fp[:-1]]]
        acc[0]+=lo;acc[1]+=hi
        areas.append(np.dot(np.diff(fp),tp[1:]+tp[:-1])/(2e6*(k-1)))
    return np.mean(areas)
def run(unit):
    t,m,start,n=unit
    key=t+'_'+m
    path=out/key/f'{start:04d}.npz'
    if path.exists():
        with np.load(path) as previous:
            if len(previous['right']) != n:
                raise ValueError(f'Different batch length at {path}. Use a fresh folder.')
        return key,start,0
    t0=time.perf_counter()
    if key not in cache:
        cache.clear()
        cache[key]=compress(t,m)
    k,y,raw,ok,ids,cls=cache[key]
    main=m.startswith('M')
    cvhits=np.empty((n,10,11),np.int32)
    right=np.zeros((n,10),np.int32)
    area=np.zeros((n,10)); picks=np.zeros((n,10),np.int8)
    acc=np.zeros((2,(k-1)*1000+1))
    for j,r in enumerate(range(start,start+n)):
        f=folds[r].repeat(k*10)
        # Every outer fold has 100 configurations and 1,000 runs per class;
        # maximizing the number correct is exactly maximizing balanced accuracy.
        freq=np.bincount(ids+len(raw)*f.astype('int32'),minlength=len(raw)*10).reshape(10,-1)
        assert np.all(freq.sum(1)==k*1000)
        total=freq.sum(0)
        pred=np.full(len(y),255,np.uint8)
        if r==0:sc=np.zeros((len(y),1 if k==2 else k))
        for i in range(10):
            count=total-freq[i]
            hits=np.zeros(len(grid),np.int32)
            for subset in np.delete(np.arange(10),i).reshape(3,3):
                val=freq[subset].sum(0)
                mask=val>0
                test=np.flatnonzero(mask)
                z,_=score(raw,ok,cls,count-val,test,k)
                hits+=(z==cls[test])@val[test]
            cvhits[j,i]=hits
            choice=int(hits.argmax())
            picks[j,i]=choice
            test=f==i
            p,s=score(raw,ok,cls,count,ids[test],k,choice)
            pred[test]=p[0]
            right[j,i]=(p[0]==y[test]).sum()
            if main: area[j,i]=roc(y[test],s[:,0],k,acc)
            if r==0:sc[test]=s[:,0].T
        assert pred.max()<k
        if r==0:
            np.savez_compressed(out/key/'first.npz',pred=pred,scores=sc,truth=y,fold=f)
    add={}
    if main:
        acc/=1000*10*n*(1 if k==2 else k)
        assert abs((acc[0,1:]+acc[1,:-1]).mean()/2-area.mean())<1e-10
        add=dict(area=area,curve=acc)
    tmp=path.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,right=right,picks=picks,cvhits=cvhits,**add)
    tmp.replace(path)
    return key,start,time.perf_counter()-t0
if __name__=='__main__':
    first=int(sys.argv[1]);last=int(sys.argv[2]);stride=int(sys.argv[3]);workers=int(sys.argv[4])
    if not 0 <= first < last <= 1000 or min(stride,workers)<1:
        sys.exit('Expected 0 <= start < stop <= 1000 and positive batch size and workers.')
    order=[tasks[i] for i in [1,3,2,0,4,5,11,8,7,9,6,10]]
    pairs=[(t,m) for t in order for m in ['M3','M2','M1','streak','delay','late','feedback'] if len(sys.argv)<6 or t+'_'+m in sys.argv[5:]]
    if not pairs or set(sys.argv[5:]) - {t+'_'+m for t,m in pairs}:
        sys.exit('Unknown task/model selection.')
    for t,m in pairs:(out/(t+'_'+m)).mkdir(parents=True,exist_ok=True)
    work=[(t,m,s,min(stride,last-s)) for s in range(first,last,stride) for t,m in pairs]
    start=time.time()
    with ProcessPoolExecutor(workers) as pool:
        pending=[pool.submit(run,u) for u in work]
        for i,f in enumerate(as_completed(pending),1):
            key,s,timing=f.result()
            msg=f'{i}/{len(work)} {key} {s} elapsed {timing:.2f} wall {time.time()-start:.1f}'
            with (out/f'log_{first}_{last}.txt').open('a') as stream: print(msg,file=stream)
            if last==1 or i%50==0 or i==len(work):print(msg,flush=True)
