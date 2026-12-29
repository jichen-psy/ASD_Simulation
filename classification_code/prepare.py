"""Create SVM features and grouped folds from the common simulation data."""
from pathlib import Path
import sys,os,hashlib,time,json
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[v]='1'
import numpy as np
import pandas as pd
base=Path(__file__).resolve().parent
tasks=[e+'012345' for e in 'ABCDEF']+['C124','E04','D03','F03','A05','C05']
grid=[.0001,.0005,.001,.005,.01,.05,.1,.5,1.,5.,10.]
models=['M1','M2','M3','streak','delay','late','feedback']
rates=[f+'_'+p for p in ('pre','early','late') for f in ('switch','stay')]
flags=['miss_'+f for f in rates]
features=['total','streak','delay','unrecovered','late_error']+rates+flags
def data(t):
    return np.fromfile(base/'input'/(t+'.bin'),'<f8').reshape(-1,17)
def create():
    (base/'input').mkdir(exist_ok=True)
    (base/'results').mkdir(exist_ok=True)

    source=base.parent/'simulation_data'
    z=np.load(source/'sampled.npz')
    d=pd.DataFrame({k:z[k] for k in ['agent','individual','cluster','environment','repetition','run_seed']})
    assert len(d)==360000
    first=np.fromfile(base/'first_fold.bin',np.uint8)
    d['fold']=first[d.individual.to_numpy()-1]
    x=z['trajectories'][:,0,:]
    y=(z['trajectories'][:,3,:]==3).astype('int8')
    assert y.shape==(360000,32)
    d['total']=y.sum(1)
    d['streak']=y[:,8:].cumprod(1).sum(1)
    ok=np.lib.stride_tricks.sliding_window_view(y[:,8:],3,axis=1).sum(2)==0
    d['unrecovered']=(~ok.any(1)).astype(int)
    d['delay']=np.where(ok.any(1),ok.argmax(1),np.nan)
    d['late_error']=y[:,20:].mean(1)
    assert d.groupby(['cluster','environment']).size().eq(10).all()
    assert d.groupby(['individual']).fold.nunique().eq(1).all()
    for phase,l,h in [('pre',0,8),('early',8,20),('late',20,32)]:
        for f in ['switch','stay']:
            key=f+'_'+phase
            elig=y[:,l:h-1]==int(f=='switch')
            adj=(x[:,l:h-1]!=x[:,l+1:h])==(f=='switch')
            n=elig.sum(1)
            d[key+'_n']=n
            d[key]=(elig&adj).sum(1)/np.where(n==0,np.nan,n)
            d['miss_'+key]=n==0

    return d

def export():
    d=create()
    for t in tasks:
        ids=list(map(int,t[1:]))
        s=d[(d.environment==ord(t[0])-65)&d.agent.isin(ids)].sort_values(['individual','agent','repetition'])
        assert np.array_equal(s.agent,np.tile(np.repeat(ids,10),1000))
        assert np.array_equal(s.individual,np.repeat(np.arange(1,1001),10*len(ids)))
        assert np.array_equal(s.repetition,np.tile(np.arange(1,11),1000*len(ids)))
        s[features].to_numpy(dtype='<f8').tofile(base/'input'/(t+'.bin'))
    folds=np.array([d.groupby('individual').fold.first().values]+[np.random.default_rng(1222+i).permutation(np.arange(1000)%10) for i in range(1,1000)],np.uint8)
    assert all((np.bincount(f)==100).all() for f in folds)
    assert len(np.unique(folds,axis=0))==1000
    assert hashlib.sha256(folds.tobytes()).hexdigest()=='bb6a9983b07921e956cce474eebdebc25eff1acd3875728dad427303e4f5d55f'
    folds.tofile(base/'input/folds.bin')

if __name__=='__main__':export()
