"""FlyWire neuron annotations (Schlegel et al. 2024; flyconnectome/flywire_annotations) aligned to a
Connectome: side, cell type, class.  The annotation table uses FlyWire release 783 root IDs."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class Annotations:
    table: pd.DataFrame            # one row per model neuron, same order as Connectome.ids
    coverage: float                # fraction of model neurons found in the annotation table

    @classmethod
    def load(cls, path_tsv, connectome) -> "Annotations":
        a = pd.read_csv(path_tsv, sep="\t", low_memory=False,
                        usecols=["root_id", "flow", "super_class", "cell_class", "cell_sub_class", "cell_type", "side", "top_nt", "top_nt_conf", "known_nt", "known_nt_source"])
        a = a.drop_duplicates("root_id").set_index("root_id")
        t = a.reindex(connectome.ids)
        cov = float(t["side"].notna().mean())
        t = t.reset_index().rename(columns={"index": "root_id"})
        return cls(table=t, coverage=cov)

    # --- mirror structure -------------------------------------------------------------------
    def side(self) -> np.ndarray:
        """0 = left, 1 = right, -1 = centre / unknown."""
        s = self.table["side"].map({"left": 0, "right": 1}).fillna(-1).astype(int).values
        return s

    def type_codes(self):
        """(codes, names): integer cell-type code per neuron (-1 = untyped)."""
        codes, names = pd.factorize(self.table["cell_type"])
        return codes, np.asarray(names)

    def unique_pairs(self):
        """Neurons of cell types that have exactly one neuron on each side.
        Returns (left_idx, right_idx, type_names), aligned."""
        codes, names = self.type_codes(); side = self.side()
        ok = (codes >= 0) & (side >= 0)
        nL = np.bincount(codes[ok & (side == 0)], minlength=len(names)); nR = np.bincount(codes[ok & (side == 1)], minlength=len(names))
        uniq = np.flatnonzero((nL == 1) & (nR == 1))
        lut_l = np.full(len(names), -1); lut_r = np.full(len(names), -1)
        iL = np.flatnonzero(ok & (side == 0)); iR = np.flatnonzero(ok & (side == 1))
        lut_l[codes[iL]] = iL; lut_r[codes[iR]] = iR          # only meaningful for unique types
        return lut_l[uniq], lut_r[uniq], names[uniq]

    def sensory_library(self, min_per_side: int = 5, classes=("olfactory", "gustatory", "mechanosensory", "thermosensory", "hygrosensory")):
        """Bilateral sensory stimuli: one entry per sensory cell type with >= min_per_side neurons on each side.
        Returns list of dicts {name, cell_class, left: idx array, right: idx array}."""
        t = self.table; side = self.side(); out = []
        sel = t[(t["super_class"] == "sensory") & t["cell_class"].isin(classes) & t["cell_type"].notna()]
        for (cc, ct), g in sel.groupby(["cell_class", "cell_type"]):
            l = g.index.values[side[g.index.values] == 0]; r = g.index.values[side[g.index.values] == 1]
            if len(l) >= min_per_side and len(r) >= min_per_side:
                out.append(dict(name=str(ct), cell_class=str(cc), left=l, right=r))
        return out

    def literature_sign(self) -> np.ndarray:
        """Sign implied by literature transmitter labels (`known_nt`), using the Shiu et al. rule
        (GABA and glutamate inhibitory, acetylcholine excitatory).  +1 / -1, or 0 where the label is
        missing, lists both an excitatory and an inhibitory fast transmitter, or names none of the three.
        '-negative' entries, peptides, nitric oxide, histamine and monoamines are ignored."""
        out = np.zeros(len(self.table), dtype=np.int8)
        for i, v in enumerate(self.table["known_nt"].values):
            if not isinstance(v, str):
                continue
            tok = {t.strip().lower() for t in v.replace(";", ",").split(",")}
            fast = tok & {"acetylcholine", "gaba", "glutamate"}
            if fast and fast <= {"gaba", "glutamate"}:
                out[i] = -1
            elif fast == {"acetylcholine"}:
                out[i] = 1
        return out
