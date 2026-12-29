"""Stable active-set solve for a stalled Newton path, same objective and penalty."""
from prepare import *
from nested import solve as original
from scipy.linalg import lstsq
def augmented(a,y,c,initial,driver):
    reg=.5/c
    ridge=np.eye(a.shape[1])*np.sqrt(reg)
    w=initial.copy()
    def loss(x):
        slack=np.maximum(0.,1.-y*(a@x))
        return slack@slack+reg*(x@x)
    for i in range(100):
        active=y*(a@w)<1
        X=np.vstack([a[active],ridge])
        target=np.r_[y[active],np.zeros(len(w))]
        # Avoid forming normal equations; the regularizer also acts on the intercept.
        sol,_,rank,_=lstsq(X,target,lapack_driver=driver)
        assert rank==len(w)
        if np.array_equal(active,y*(a@sol)<1):
            residual=reg*sol-a.T@(y*np.maximum(0,1.-y*(a@sol)))
            err=np.linalg.norm(residual)
            assert err<1e-6,(driver,c,err)
            return sol,i+1,float(err),int(active.sum())
        step=sol-w; current=loss(w)
        for j in range(40):
            if loss(w+step)<=current+1e-13*max(current,1):break
            step*=.5
        w+=step
    raise RuntimeError(('Active set not stable',driver,c))

def solve(a,y,c,w):
    try:return original(a,y,c,w)
    except RuntimeError as exc:
        if str(exc)!='Newton failed':raise
    # Warm-started pivoted QR and cold-started divide-and-conquer SVD.
    first=augmented(a,y,c,w,'gelsy')
    second=augmented(a,y,c,np.zeros_like(w),'gelsd')
    delta=np.linalg.norm(first[0]-second[0])
    assert delta<1e-7 and first[3]==second[3],(first[1:],second[1:],delta)
    key=hashlib.sha256(a.tobytes()+y.tobytes()+str(c).encode()).hexdigest()
    payload=dict(key=key,C=c,n=len(y),d=len(w),active=first[3],norm_difference=delta,
       qr_iterations=first[1],svd_iterations=second[1],qr_gradient=first[2],svd_gradient=second[2])
    (base/'results'/('solver_fallback_'+key[:12]+'.json')).write_text(json.dumps(payload,indent=2))
    print('augmented QR + SVD',payload,flush=True)
    return first[0]
