"""Convert export_examples.m outputs into the three illustration inputs."""
from pathlib import Path
import argparse
import numpy as np
from scipy.io import loadmat, savemat

def pack(source, target):
    arrays = {}
    states = {}
    fields = ('action truth cue1 cue2 pos_prior learn_cue1_hist true_cue1_hist '
              'learn_cue2_hist true_cue2_hist prob').split()
    for name in 'A0 A5 B0 B1 C0 C2 D0 D3 E0 E4'.split():
        result = loadmat(source/(name+'.mat'), simplify_cells=True)['result']
        for field in fields:
            v = result[field]
            if v.shape[0] != 32 or not np.isfinite(v).all():
                raise ValueError((name, field))
            arrays[name+'_'+field] = v
        np.testing.assert_allclose(result['prob'].sum(axis=1), 1)
        if name.startswith('A'):
            states[name] = {k: result[k] for k in ('action', 'truth', 'MDP')}
    target.mkdir(exist_ok=True, parents=True)
    for name, result in states.items():
        savemat(target/(name+'.mat'), {'result':result}, do_compression=True)
    np.savez_compressed(target/'pairs.npz', **arrays)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    args = parser.parse_args()
    pack(args.source, args.target)
