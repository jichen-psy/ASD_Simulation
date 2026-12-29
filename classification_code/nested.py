"""Uncompressed Newton solver used by the SVM fallback path."""
import numpy as np
def solve(Z,y,c,b):
 lam=.5/c
 for i in range(100):
  r=np.maximum(0,1-y*(Z@b))
  g=lam*b-Z.T@(y*r)
  active=Z[r>0]
  step=np.linalg.solve(active.T@active+lam*np.eye(len(b)),g)
  if np.linalg.norm(step)<1e-9:return b
  f=lam*(b@b)+r@r
  for _ in range(32):
   v=b-step
   u=np.maximum(0,1-y*(Z@v))
   if lam*(v@v)+u@u<=f+1e-9:break
   step*=.5
  b=v
 raise RuntimeError('Newton failed')
