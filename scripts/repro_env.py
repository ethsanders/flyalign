"""Reproducibility check (docs/repro_results.md): record the analysis environment of this machine and sha256 of input files.
  python scripts/repro_env.py --out FILE.json [--hash DIR_OR_FILE ...]
Records host, CPU, thread variables, Python and library versions, the BLAS numpy is linked against, and the sha256 of every
file under each --hash path (relative names).  Reads only; computes nothing of the study."""
import argparse, hashlib, io, json, os, platform, socket, sys, contextlib
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--hash', nargs='*', default=[]); a = ap.parse_args()


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()


def ver(m):
    try: return __import__(m).__version__
    except Exception as e: return None


cpu = None
try: cpu = next(l.split(':', 1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name'))
except Exception: pass
import numpy as np
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    try: np.show_config()
    except Exception: pass
blas = None
try:
    cfg = np.show_config(mode='dicts'); bl = cfg.get('Build Dependencies', {}).get('blas', {}); blas = dict(name=bl.get('name'), version=bl.get('version'))
except Exception: pass
try:
    from threadpoolctl import threadpool_info; pools = [dict(api=p.get('internal_api'), version=p.get('version'), threads=p.get('num_threads'), arch=p.get('architecture')) for p in threadpool_info()]
except Exception: pools = None
out = dict(host=socket.gethostname(), cpu=cpu, nproc=os.cpu_count(), platform=platform.platform(), python=sys.version.split()[0],
           versions={m: ver(m) for m in ('numpy', 'scipy', 'sklearn', 'torch', 'pandas', 'pyarrow')}, blas=blas, threadpools=pools,
           threads={k: os.environ.get(k) for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'SLURM_CPUS_PER_TASK')},
           flyalign_env={k: v for k, v in sorted(os.environ.items()) if k.startswith('FLYALIGN_')}, sha256={})
for h in a.hash:
    p = Path(h)
    files = [p] if p.is_file() else sorted(q for q in p.rglob('*') if q.is_file()) if p.exists() else []
    out['sha256'][h if p.exists() else h + ' (missing)'] = {str(q.relative_to(p) if p.is_dir() else q.name).replace('\\', '/'): sha(q) for q in files}
json.dump(out, open(a.out, 'w'), indent=1); print('written', a.out)
