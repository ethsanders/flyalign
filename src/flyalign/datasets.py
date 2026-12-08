"""Public connectome files: where they come from, their checksums and licences, a downloader, and loaders.

Nothing is redistributed with flyalign.  `download` fetches the official public files over HTTPS, writes each to
<name>.part, checks its SHA-256 against the value below and only then renames it.  A file whose checksum does not
match is left as .part and an error is raised; it is never loaded.

Licences (checked 2026-12-08; confirm on the source pages before any use):
  flywire783   Shiu et al. 2024 model files (github.com/philshiu/Drosophila_brain_model): code and files MIT.
               The connectome itself derives from FlyWire, whose published data are CC BY-NC 4.0
               (flywire.ai/guidelines); cite Dorkenwald et al. 2024, Schlegel et al. 2024 and Shiu et al. 2024.
  flywire_annotations  Schlegel et al. 2024 (github.com/flyconnectome/flywire_annotations); the repository has no
               licence file; the annotations describe FlyWire data (CC BY-NC 4.0).  Cite Schlegel et al. 2024.
  malecns1.0   Male CNS v1.0 (Berg et al. 2026; male-cns.janelia.org): CC BY (the download page; the flycns
               package states CC BY 4.0).  Cite Berg et al. 2026.
"""
from __future__ import annotations
import hashlib
import shutil
import urllib.request
from pathlib import Path

_SHIU = "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960"
_ANNOT = "https://raw.githubusercontent.com/flyconnectome/flywire_annotations/a83b2776d60d5764cef36b927f5f9679c16c47a2/supplemental_files"
_MALE = "https://storage.googleapis.com/flyem-male-cns/v1.0/connectome-data/flat-connectome"

# name -> list of (file name, url, sha256).  The FlyWire model files are pinned to the commit the study used; their
# SHA-256 are the ones recorded in every simulation's metadata (results/*/meta_*.json).  The male CNS checksums are
# those of cluster/checksums.sha256.  The annotation table is pinned to a commit; its checksum was recorded on
# 2026-12-08 (the study did not record one).
DATASETS = {
    "flywire783": [
        ("Completeness_783.csv", f"{_SHIU}/Completeness_783.csv", "bbb847a4cc2caaa7a16349722d220c087317b946d148d4d592d94d250617a311"),
        ("Connectivity_783.parquet", f"{_SHIU}/Connectivity_783.parquet", "efeb23fb99098e9c390f6869969b2a121a2ee92c833cfc45ecb2c1d8e1af0347"),
        ("Supplemental_file1_neuron_annotations.tsv", f"{_ANNOT}/Supplemental_file1_neuron_annotations.tsv",
         "b214970b55d2fbe0853bba536fdcb9e28730f4eb7ab06f600491df795da683cd"),
    ],
    "malecns1.0": [
        ("body-annotations-male-cns-v1.0-minconf-0.5.feather", f"{_MALE}/body-annotations-male-cns-v1.0-minconf-0.5.feather",
         "2177e246113e4cfbf1e7772ec37c6da1955ff22e8063d0b1f833101f99a9a3b2"),
        ("body-neurotransmitters-male-cns-v1.0.feather", f"{_MALE}/body-neurotransmitters-male-cns-v1.0.feather",
         "95c9289220663abeb3409f3ad9e5a7f8a53f8093f5139d15502cd08da8879621"),
        ("connectome-weights-male-cns-v1.0-minconf-0.5.feather", f"{_MALE}/connectome-weights-male-cns-v1.0-minconf-0.5.feather",
         "e35da783d1c686b2b58b3b87cd6a403ae43bfcfba8bff28e08ef752c1a56afc1"),
    ],
}
SIZES_APPROX = {"flywire783": "about 0.2 GB", "malecns1.0": "about 1.1 GB"}


def sha256(path, chunk=1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


def download(name: str, dest, overwrite: bool = False, log=print) -> Path:
    """Fetch dataset `name` into dest/<name>/ and verify every file.  Returns the folder."""
    if name not in DATASETS:
        raise KeyError(f"unknown dataset {name!r}; choose from {sorted(DATASETS)}")
    folder = Path(dest) / name; folder.mkdir(parents=True, exist_ok=True)
    for fn, url, want in DATASETS[name]:
        out = folder / fn
        if out.exists() and not overwrite:
            if sha256(out) == want:
                log(f"ok (present)  {out}"); continue
            raise ValueError(f"{out} exists but its SHA-256 does not match; delete it or pass overwrite=True")
        part = out.with_suffix(out.suffix + ".part"); log(f"downloading   {url}")
        with urllib.request.urlopen(url) as r, open(part, "wb") as f:      # binary: no line-ending conversion
            shutil.copyfileobj(r, f, 1 << 20)
        got = sha256(part)
        if got != want:
            raise ValueError(f"checksum mismatch for {fn}: got {got}, expected {want}; left at {part}")
        part.replace(out); log(f"ok (verified) {out}")
    return folder


def verify(name: str, folder) -> dict:
    """{file: True/False/None (missing)} for the files of dataset `name` in `folder`."""
    folder = Path(folder)
    return {fn: (sha256(folder / fn) == want) if (folder / fn).exists() else None for fn, _, want in DATASETS[name]}


# ---- loading ------------------------------------------------------------------------------------------------------
def load_brain(spec: str):
    """Load a Brain from a short spec string:
      flywire783:<folder>      folder made by `download('flywire783', ...)` (or the three files placed there)
      malecns1.0:<folder>      folder made by `download('malecns1.0', ...)`; brain only, as in the study
      tables:<folder>          your own connectome: neurons.csv (id, cell_type, side [left|right|...], sensory [0|1])
                               and edges.csv (pre, post, weight = signed synapse count), ids as in neurons.csv
      synthetic:a|b|detector[:seed]  the tiny synthetic connectomes of flyalign.synthetic
    """
    kind, _, arg = spec.partition(":")
    from .brains import Brain
    if kind == "flywire783":
        f = Path(arg)
        return Brain.flywire(f, f / "Supplemental_file1_neuron_annotations.tsv", "783")
    if kind == "malecns1.0":
        return Brain.malecns_official(Path(arg))
    if kind == "tables":
        return from_tables(Path(arg) / "neurons.csv", Path(arg) / "edges.csv")
    if kind == "synthetic":
        from .synthetic import make_pair, make_detector_pair
        which, _, seed = arg.partition(":"); seed = int(seed or 0)
        if which == "detector":
            return make_detector_pair(seed)[1]
        return dict(zip("ab", make_pair(seed)))[which]
    raise ValueError(f"unknown connectome spec {spec!r}")


def from_tables(neurons_csv, edges_csv, name: str | None = None):
    """Brain from two plain tables (see load_brain).  Side: 'left'/'L'/0 and 'right'/'R'/1; anything else = centre."""
    import numpy as np, pandas as pd, scipy.sparse as sp
    from .brains import Brain
    from .connectome import Connectome, sha256_file
    nd = pd.read_csv(neurons_csv).drop_duplicates("id").sort_values("id")
    ids = nd["id"].to_numpy(np.int64); n = len(ids)
    e = pd.read_csv(edges_csv)
    ip = np.searchsorted(ids, e["pre"].to_numpy(np.int64)); iq = np.searchsorted(ids, e["post"].to_numpy(np.int64))
    ip[ip == n] = 0; iq[iq == n] = 0
    ok = (ids[ip] == e["pre"].to_numpy()) & (ids[iq] == e["post"].to_numpy())
    C = sp.csr_matrix((e["weight"].to_numpy(np.int32)[ok], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32); C.sort_indices()
    smap = {"left": 0, "l": 0, "0": 0, "right": 1, "r": 1, "1": 1}
    side = nd["side"].astype(str).str.lower().map(smap).fillna(-1).astype(int).to_numpy()
    con = Connectome(ids, C, dict(source="tables", sha256_neurons=sha256_file(neurons_csv), sha256_edges=sha256_file(edges_csv),
                                  n_neurons=n, n_connections=int(C.nnz), n_edges_dropped=int((~ok).sum())))
    return Brain(name or Path(neurons_csv).parent.name, con, nd["cell_type"].fillna("").astype(str).to_numpy(), side,
                 nd["sensory"].astype(bool).to_numpy(), 1.0, dict(dataset="tables"))
