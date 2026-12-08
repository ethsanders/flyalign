<<<<<<< HEAD
"""A `Brain` is one wiring instance with the labels the cross-individual analyses need: cell type, side and
which neurons are sensory.  Two loaders: FlyWire (female, Shiu et al. files + Schlegel et al. annotations) and the
male CNS (Berg et al. 2026, v1.0).  Everything downstream (stimulus libraries, frames, group wiring) is written
against this class, so adding another animal means adding another loader.

Frames: activity is summarised per (cell type, side) group and written in a *stimulus-centred* order
[stimulated side | other side], so that 'left stimulation of brain A' and 'right stimulation of brain B' line up.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
import pandas as pd
import scipy.sparse as sp
from .connectome import Connectome, sha256_file

SIDES = ("left", "right")


@dataclass
class Brain:
    name: str
    con: Connectome
    cell_type: np.ndarray           # (N,) str, '' = untyped
    side: np.ndarray                # (N,) 0 = left, 1 = right, -1 = centre / unknown
    sensory: np.ndarray             # (N,) bool
    w_scale: float = 1.0            # multiplies w_syn (synapse-detection calibration, see calibrate_to)
    info: dict = field(default_factory=dict)

    @property
    def n(self) -> int:
        return self.con.n

    def weights(self, w_syn: float, dtype=np.float64):
        return self.con.weights(w_syn * self.w_scale, dtype)

    # ---- loaders ---------------------------------------------------------------------------------------
    @classmethod
    def flywire(cls, data_dir, annot_tsv, version: str = "783") -> "Brain":
        from .annotations import Annotations
        d = Path(data_dir)
        # the Shiu et al. repository names its v630 files differently from its v783 files
        files = {"630": ("2023_03_23_completeness_630_final.csv", "2023_03_23_connectivity_630_final.parquet")}.get(
            str(version), (f"Completeness_{version}.csv", f"Connectivity_{version}.parquet"))
        con = Connectome.from_shiu_files(d / files[0], d / files[1])
        ann = Annotations.load(annot_tsv, con); t = ann.table
        ct = t["cell_type"].fillna("").astype(str).values
        info = dict(dataset=f"FlyWire v{version} (Shiu et al. files), annotations Schlegel et al.", cell_class=t["cell_class"].fillna("").astype(str).values)
        return cls(f"flywire{version}", con, ct, ann.side(), (t["super_class"] == "sensory").values, 1.0, info)

    @classmethod
    def malecns_prebuilt(cls, folder, drop_vnc: bool = True) -> "Brain":
        """Male CNS v1.0 from the network files published by the brainfly project (MIT code, CC BY 4.0 data):
        weights.npz holds signed synapse counts divided by each neuron's total input; integer counts are
        recovered here only up to a factor common to all inputs of a neuron, which that division erases.
        KNOWN DEFECT: against the official files 763 of 21,884,935 connections come out too small (380 postsynaptic
        neurons).  Use the official files for anything that is reported (docs/analysis_plan_official_rerun.md).
        Signs follow that build: GABA, glutamate and histamine consensus transmitters are inhibitory.
        Cell type = the FlyWire-matched type where the male CNS annotations give one, else the male type.
        With drop_vnc the nerve-cord neurons are removed so the model covers what FlyWire covers (brain + optic lobes,
        with ascending axons left without their cord inputs)."""
        folder = Path(folder)
        b = np.load(folder / "brain.npz", allow_pickle=False)
        W = sp.load_npz(folder / "weights.npz").tocsr()                 # rows postsynaptic
        n = W.shape[0]; ip = W.indptr; d = np.abs(W.data).astype(np.float64)
        rows = np.repeat(np.arange(n), np.diff(ip)); nz = np.flatnonzero(np.diff(ip) > 0)
        inv_min = np.zeros(n); inv_min[nz] = 1.0 / np.minimum.reduceat(d, ip[:-1][nz])
        total = np.zeros(n); pending = nz
        for k in range(1, 200):                                         # row total = k / (smallest weight), smallest k that makes every entry an integer
            tk = np.zeros(n); tk[pending] = np.rint(k * inv_min[pending])
            m = np.isin(rows, pending); c = d[m] * tk[rows[m]]
            bad = np.zeros(n, bool); np.logical_or.at(bad, rows[m], np.abs(c - np.rint(c)) > 0.02)
            good = pending[~bad[pending]]; total[good] = tk[good]; pending = pending[bad[pending]]
            if len(pending) == 0:
                break
        if len(pending):
            raise ValueError(f"could not recover integer synapse counts for {len(pending)} neurons")
        cnt = np.rint(d * total[rows]).astype(np.int32) * np.sign(W.data).astype(np.int32)
        C = sp.csr_matrix((cnt, (W.indices, rows)), shape=(n, n), dtype=np.int32)       # rows presynaptic
        sc = b["superclass"].astype(str)
        keep = np.ones(n, bool)
        if drop_vnc:
            keep = ~(np.char.startswith(sc, "vnc") | (sc == "ENS"))
        ki = np.flatnonzero(keep); C = C[ki][:, ki].tocsr(); C.sort_indices()
        prov = dict(source="github.com/joshuabradley012/brainfly release brain-v2 (built from MaleCNS v1.0 flat files, minconf 0.5)",
                    sha256_brain=sha256_file(folder / "brain.npz"), sha256_weights=sha256_file(folder / "weights.npz"),
                    drop_vnc=drop_vnc, n_neurons=int(len(ki)), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=b["ids"][ki].astype(np.int64), counts=C, provenance=prov)
        side = pd.Series(b["side"][ki].astype(str)).map({"L": 0, "R": 1}).fillna(-1).astype(int).values
        info = dict(dataset="MaleCNS v1.0 (Berg et al. 2026), via brainfly prebuilt files", superclass=sc[ki])
        return cls("malecns1.0", con, b["cell_type"][ki].astype(str), side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    @classmethod
    def malecns_official(cls, raw_dir, drop_vnc: bool = True) -> "Brain":
        """Male CNS v1.0 from the official flat files (minconf 0.5): body annotations, consensus transmitters and
        connection weights, read directly, so the synapse counts are the published integers.
        Same rules as malecns_prebuilt, and the same result except for the connection counts that route cannot
        recover (tests/test_malecns_official.py): neurons = annotated bodies with a superclass; GABA, glutamate and
        histamine consensus transmitters inhibitory, everything else excitatory; cell type = flywireType where
        given, else type; side = somaSide where given, else rootSide; drop_vnc removes superclass vnc* and ENS."""
        import pyarrow.feather as feather
        raw = Path(raw_dir)
        f_ann = raw / "body-annotations-male-cns-v1.0-minconf-0.5.feather"
        f_nt = raw / "body-neurotransmitters-male-cns-v1.0.feather"
        f_w = raw / "connectome-weights-male-cns-v1.0-minconf-0.5.feather"
        nodes = feather.read_table(f_ann, columns=["bodyId", "superclass", "flywireType", "type", "somaSide", "rootSide"]).to_pandas()
        nodes = nodes[nodes["superclass"].fillna("") != ""].drop_duplicates("bodyId").sort_values("bodyId").set_index("bodyId")
        ids = nodes.index.to_numpy(np.int64); n = len(ids)
        nt = feather.read_table(f_nt, columns=["body", "consensus_nt"]).to_pandas()
        nt = nt.drop_duplicates("body").set_index("body")["consensus_nt"].reindex(ids).fillna("unclear").str.lower()
        sign = np.where(nt.str.contains("gaba|glutamate|histamine").to_numpy(dtype=bool), -1, 1).astype(np.int32)
        tab = feather.read_table(f_w, columns=["body_pre", "body_post", "weight"], memory_map=True)
        pre, post, w = (tab.column(c).to_numpy() for c in ("body_pre", "body_post", "weight"))
        ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
        ok = (ids[ip] == pre) & (ids[iq] == post)                        # both ends are annotated bodies
        C = sp.csr_matrix((w[ok].astype(np.int32) * sign[ip[ok]], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32)   # rows presynaptic
        del tab, pre, post, w, ip, iq, ok
        sc = nodes["superclass"].astype(str).to_numpy(dtype=str)
        keep = np.ones(n, bool)
        if drop_vnc:
            keep = ~(np.char.startswith(sc, "vnc") | (sc == "ENS"))
        ki = np.flatnonzero(keep); C = C[ki][:, ki].tocsr(); C.sort_indices()
        prov = dict(source="MaleCNS v1.0 official flat files (storage.googleapis.com/flyem-male-cns/v1.0/connectome-data/flat-connectome, minconf 0.5)",
                    sha256_annotations=sha256_file(f_ann), sha256_neurotransmitters=sha256_file(f_nt), sha256_weights=sha256_file(f_w),
                    drop_vnc=drop_vnc, n_neurons=int(len(ki)), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=ids[ki], counts=C, provenance=prov)
        side = nodes["somaSide"].combine_first(nodes["rootSide"]).map({"L": 0, "R": 1}).fillna(-1).astype(int).to_numpy()[ki]
        ct = nodes["flywireType"].combine_first(nodes["type"]).fillna("").astype(str).to_numpy(dtype=str)[ki]
        root_side = nodes["rootSide"].map({"L": 0, "R": 1}).fillna(-1).astype(int).to_numpy()[ki]
        info = dict(dataset="MaleCNS v1.0 (Berg et al. 2026), official flat files", superclass=sc[ki], root_side=root_side)
        return cls("malecns1.0", con, ct, side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    @classmethod
    def banc(cls, raw_dir, drop_vnc: bool = True, min_count: int = 1) -> "Brain":
        """BANC v888 (Bates, Phelps, Kim, Yang et al. 2026; one adult female, brain and nerve cord) from the two
        compiled tables banc_888_meta.feather and banc_888_edgelist_simple_v2.feather (CC BY 4.0).
        Rules, parallel to the male CNS loader: neurons = rows with a super_class other than glia, trachea or
        not_a_neuron; with drop_vnc only the central brain and optic lobes are kept, plus ascending neurons
        (super_class ascending*, sensory_ascending), as for the male brain; GABA, glutamate and histamine predicted
        transmitters inhibitory, everything else (and no prediction) excitatory; cell type = fafb_cell_type (the
        FlyWire-matched type) where given, else cell_type; side from the side column; sensory = super_class
        containing 'sensory'.  Connections: integer synapse counts as published, at least min_count synapses (the
        FlyWire and male files used here are not thresholded, so the default is 1).
        Known limits (docs/more_animals.md): the optic lobes are not complete, sensory subtypes are annotated more
        finely on one side than on the other, and synapse detection differs several-fold from FlyWire's."""
        import pyarrow.feather as feather
        raw = Path(raw_dir); f_meta = raw / "banc_888_meta.feather"; f_edge = raw / "banc_888_edgelist_simple_v2.feather"
        cols = ["banc_888_id", "super_class", "region", "side", "cell_type", "fafb_cell_type", "neurotransmitter_predicted"]
        m = feather.read_table(f_meta, columns=cols).to_pandas(); s = lambda c: m[c].fillna("").astype(str).to_numpy(dtype=str)
        sc, region = s("super_class"), s("region")
        keep = ~np.isin(sc, ["", "glia", "trachea", "not_a_neuron"])
        if drop_vnc:
            keep &= np.isin(region, ["central_brain", "optic_lobe"]) | np.char.startswith(sc, "ascending") | (sc == "sensory_ascending")
        ids_all = m["banc_888_id"].astype(np.int64).to_numpy(); o = np.argsort(ids_all[keep], kind="stable"); ki = np.flatnonzero(keep)[o]
        ids = ids_all[ki]; n = len(ids); assert len(np.unique(ids)) == n
        nt = s("neurotransmitter_predicted")[ki]; sign = np.where(np.isin(nt, ["gaba", "glutamate", "histamine"]), -1, 1).astype(np.int32)
        e = feather.read_table(f_edge, columns=["pre", "post", "count"]).to_pandas()
        pre, post, w = e["pre"].astype(np.int64).to_numpy(), e["post"].astype(np.int64).to_numpy(), e["count"].to_numpy(); del e
        ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
        ok = (ids[ip] == pre) & (ids[iq] == post) & (w >= min_count) & (pre != post)
        C = sp.csr_matrix((w[ok].astype(np.int32) * sign[ip[ok]], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32); C.sort_indices()
        prov = dict(source="BANC v888 compiled tables (gs://lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888, CC BY 4.0), v2 synapses",
                    sha256_meta=sha256_file(f_meta), sha256_edgelist=sha256_file(f_edge), drop_vnc=drop_vnc, min_count=min_count,
                    n_neurons=int(n), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=ids, counts=C, provenance=prov)
        ft, ct = s("fafb_cell_type")[ki], s("cell_type")[ki]; cell_type = np.where(ft != "", ft, ct).astype(str)
        side = pd.Series(s("side")[ki]).map({"left": 0, "right": 1}).fillna(-1).astype(int).to_numpy()
        info = dict(dataset="BANC v888 (Bates, Phelps, Kim, Yang et al. 2026)", superclass=sc[ki], region=region[ki])
        return cls("banc888", con, cell_type, side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    # ---- nerve cords (docs/analysis_plan_vnc.md) --------------------------------------------------------
    # The ventral nerve cord of each animal, built by the rules of the brain loaders above with the selection reversed:
    # nerve-cord neurons plus ascending and descending neurons (descending axons are kept without their brain inputs,
    # as the brain builds keep ascending axons without their cord inputs).  Cell type = the MANC-matched type where the
    # dataset gives one (the nerve-cord counterpart of the FlyWire-matched type the brain loaders use), else the
    # dataset's own type; BANC matches prefixed 'auto:' are automatic and are not used.
    @staticmethod
    def _vnc_keep(superclass: np.ndarray, in_cord: np.ndarray) -> np.ndarray:
        sc = np.asarray(superclass, dtype=str)
        return in_cord | (np.char.find(sc, "ascending") >= 0) | (np.char.find(sc, "descending") >= 0)

    @classmethod
    def malecns_vnc_official(cls, raw_dir) -> "Brain":
        """Male CNS v1.0 nerve cord from the official flat files (minconf 0.5).  Neurons: annotated bodies whose
        superclass starts with 'vnc' or contains 'ascending' or 'descending'.  Signs, connections and sides exactly as
        in malecns_official; cell type = mancType where given, else type."""
        import pyarrow.feather as feather
        raw = Path(raw_dir)
        f_ann = raw / "body-annotations-male-cns-v1.0-minconf-0.5.feather"
        f_nt = raw / "body-neurotransmitters-male-cns-v1.0.feather"
        f_w = raw / "connectome-weights-male-cns-v1.0-minconf-0.5.feather"
        nodes = feather.read_table(f_ann, columns=["bodyId", "superclass", "mancType", "type", "somaSide", "rootSide", "class", "subclass", "entryNerve"]).to_pandas()
        nodes = nodes[nodes["superclass"].fillna("") != ""].drop_duplicates("bodyId").sort_values("bodyId")
        sc0 = nodes["superclass"].astype(str).to_numpy(dtype=str)
        nodes = nodes[cls._vnc_keep(sc0, np.char.startswith(sc0, "vnc"))].set_index("bodyId")
        ids = nodes.index.to_numpy(np.int64); n = len(ids)
        nt = feather.read_table(f_nt, columns=["body", "consensus_nt"]).to_pandas()
        nt = nt.drop_duplicates("body").set_index("body")["consensus_nt"].reindex(ids).fillna("unclear").str.lower()
        sign = np.where(nt.str.contains("gaba|glutamate|histamine").to_numpy(dtype=bool), -1, 1).astype(np.int32)
        tab = feather.read_table(f_w, columns=["body_pre", "body_post", "weight"], memory_map=True)
        pre, post, w = (tab.column(c).to_numpy() for c in ("body_pre", "body_post", "weight"))
        ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
        ok = (ids[ip] == pre) & (ids[iq] == post)
        C = sp.csr_matrix((w[ok].astype(np.int32) * sign[ip[ok]], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32); C.sort_indices()
        del tab, pre, post, w, ip, iq, ok
        sc = nodes["superclass"].astype(str).to_numpy(dtype=str)
        prov = dict(source="MaleCNS v1.0 official flat files (storage.googleapis.com/flyem-male-cns/v1.0/connectome-data/flat-connectome, minconf 0.5), nerve cord",
                    sha256_annotations=sha256_file(f_ann), sha256_neurotransmitters=sha256_file(f_nt), sha256_weights=sha256_file(f_w),
                    region="vnc", n_neurons=int(n), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=ids, counts=C, provenance=prov)
        side = nodes["somaSide"].combine_first(nodes["rootSide"]).map({"L": 0, "R": 1}).fillna(-1).astype(int).to_numpy()
        ct = nodes["mancType"].replace("", np.nan).combine_first(nodes["type"]).fillna("").astype(str).to_numpy(dtype=str)
        f = lambda c: nodes[c].fillna("").astype(str).to_numpy(dtype=str)
        info = dict(dataset="MaleCNS v1.0 (Berg et al. 2026), official flat files, nerve cord", superclass=sc, cell_class=f("class"), subclass=f("subclass"),
                    entry_nerve=f("entryNerve"), own_type=f("type"))
        return cls("malecns1.0_vnc", con, ct, side, np.char.find(sc, "sensory") >= 0, 1.0, info)

    @classmethod
    def banc_vnc(cls, raw_dir, min_count: int = 1) -> "Brain":
        """BANC v888 nerve cord from the two compiled tables.  Neurons: rows with a super_class other than glia, trachea
        or not_a_neuron whose region is ventral_nerve_cord or whose super_class contains 'ascending' or 'descending'.
        Signs, connections and sides exactly as in banc; cell type = manc_cell_type where given and not 'auto:',
        else cell_type."""
        import pyarrow.feather as feather
        raw = Path(raw_dir); f_meta = raw / "banc_888_meta.feather"; f_edge = raw / "banc_888_edgelist_simple_v2.feather"
        cols = ["banc_888_id", "super_class", "region", "side", "cell_type", "manc_cell_type", "neurotransmitter_predicted", "cell_class", "cell_sub_class", "body_part_sensory", "nerve"]
        m = feather.read_table(f_meta, columns=cols).to_pandas(); s = lambda c: m[c].fillna("").astype(str).to_numpy(dtype=str)
        sc, region = s("super_class"), s("region")
        keep = ~np.isin(sc, ["", "glia", "trachea", "not_a_neuron"]) & cls._vnc_keep(sc, region == "ventral_nerve_cord")
        ids_all = m["banc_888_id"].astype(np.int64).to_numpy(); o = np.argsort(ids_all[keep], kind="stable"); ki = np.flatnonzero(keep)[o]
        ids = ids_all[ki]; n = len(ids); assert len(np.unique(ids)) == n
        nt = s("neurotransmitter_predicted")[ki]; sign = np.where(np.isin(nt, ["gaba", "glutamate", "histamine"]), -1, 1).astype(np.int32)
        e = feather.read_table(f_edge, columns=["pre", "post", "count"]).to_pandas()
        pre, post, w = e["pre"].astype(np.int64).to_numpy(), e["post"].astype(np.int64).to_numpy(), e["count"].to_numpy(); del e
        ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
        ok = (ids[ip] == pre) & (ids[iq] == post) & (w >= min_count) & (pre != post)
        C = sp.csr_matrix((w[ok].astype(np.int32) * sign[ip[ok]], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32); C.sort_indices()
        prov = dict(source="BANC v888 compiled tables (gs://lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888, CC BY 4.0), v2 synapses, nerve cord",
                    sha256_meta=sha256_file(f_meta), sha256_edgelist=sha256_file(f_edge), region="vnc", min_count=min_count,
                    n_neurons=int(n), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=ids, counts=C, provenance=prov)
        mt, ct = s("manc_cell_type")[ki], s("cell_type")[ki]; use = (mt != "") & ~np.char.startswith(mt, "auto:")
        cell_type = np.where(use, mt, ct).astype(str)
        side = pd.Series(s("side")[ki]).map({"left": 0, "right": 1}).fillna(-1).astype(int).to_numpy()
        info = dict(dataset="BANC v888 (Bates, Phelps, Kim, Yang et al. 2026), nerve cord", superclass=sc[ki], region=region[ki], cell_class=s("cell_class")[ki],
                    subclass=s("cell_sub_class")[ki], body_part=s("body_part_sensory")[ki], nerve=s("nerve")[ki], own_type=ct)
        return cls("banc888_vnc", con, cell_type, side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    # ---- groups ----------------------------------------------------------------------------------------
    def group_matrix(self, types: np.ndarray, which: str = "all"):
        """P (N, 2T): neuron -> (type, side) group, columns ordered type*2 + side.  which: all | readout | sensory.
        Returns (P, n_per_group)."""
        lut = {t: i for i, t in enumerate(types)}
        code = np.array([lut.get(t, -1) for t in self.cell_type])
        ok = (code >= 0) & (self.side >= 0)
        if which == "readout": ok &= ~self.sensory
        if which == "sensory": ok &= self.sensory
        i = np.flatnonzero(ok)
        P = sp.csr_matrix((np.ones(len(i)), (i, code[i] * 2 + self.side[i])), shape=(self.n, 2 * len(types)))
        return P, np.asarray(P.sum(0)).ravel()

    def group_wiring(self, types: np.ndarray):
        """Signed synapse totals between (type, side) groups, in units of the reference synapse (w_scale applied)."""
        P, n = self.group_matrix(types, "all")
        return (P.T @ self.con.counts.astype(float) @ P).tocsr() * self.w_scale, n

    def sensory_channels(self, min_per_side: int = 5) -> dict:
        """{type: (left idx, right idx)} for sensory cell types with at least min_per_side neurons on each side."""
        out = {}
        s = pd.DataFrame(dict(t=self.cell_type, side=self.side, i=np.arange(self.n)))[self.sensory & (self.cell_type != "") & (self.side >= 0)]
        for t, g in s.groupby("t"):
            l, r = g.i.values[g.side.values == 0], g.i.values[g.side.values == 1]
            if len(l) >= min_per_side and len(r) >= min_per_side:
                out[str(t)] = (l, r)
        return out

    def mean_input(self, types: np.ndarray):
        """Mean number of input synapses per neuron (unsigned, raw counts) for each type, readout neurons only; NaN if absent."""
        tot = np.asarray(abs(self.con.counts).sum(0)).ravel().astype(float)
        lut = {t: i for i, t in enumerate(types)}
        code = np.array([lut.get(t, -1) for t in self.cell_type]); ok = (code >= 0) & ~self.sensory
        s = np.bincount(code[ok], weights=tot[ok], minlength=len(types)); k = np.bincount(code[ok], minlength=len(types))
        return np.where(k > 0, s / np.maximum(k, 1), np.nan)

    def calibrate_to(self, ref: "Brain", types: np.ndarray) -> float:
        """Set w_scale so that a typical neuron receives as much total synaptic weight as its counterpart in `ref`:
        w_scale = median over shared types of (ref mean input synapses) / (own mean input synapses).
        Uses wiring only; corrects for the two datasets detecting different numbers of synapses per contact."""
        a, b = ref.mean_input(types), self.mean_input(types)
        m = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
        self.w_scale = float(np.median(a[m] / b[m]))
        self.info["calibration"] = dict(reference=ref.name, n_types=int(m.sum()), w_scale=self.w_scale,
                                        iqr=[float(np.quantile(a[m] / b[m], q)) for q in (0.25, 0.75)])
        return self.w_scale


def shared_types(*brains: Brain) -> np.ndarray:
    """Cell types that have at least one non-sensory neuron on each side in every brain (sorted)."""
    sets = []
    for b in brains:
        ok = (b.cell_type != "") & ~b.sensory
        l = set(b.cell_type[ok & (b.side == 0)]); r = set(b.cell_type[ok & (b.side == 1)])
        sets.append(l & r)
    return np.array(sorted(set.intersection(*sets)))


def frame_order(n_types: int, stim_side: int) -> np.ndarray:
    """Column order that turns [type*2 + side] into [stimulated side | other side]."""
    a = np.arange(n_types) * 2
    return np.concatenate([a + stim_side, a + 1 - stim_side])
=======
"""A `Brain` is one wiring instance with the labels the cross-individual analyses need: cell type, side and
which neurons are sensory.  Two loaders: FlyWire (female, Shiu et al. files + Schlegel et al. annotations) and the
male CNS (Berg et al. 2026, v1.0).  Everything downstream (stimulus libraries, frames, group wiring) is written
against this class, so adding another animal means adding another loader.

Frames: activity is summarised per (cell type, side) group and written in a *stimulus-centred* order
[stimulated side | other side], so that 'left stimulation of brain A' and 'right stimulation of brain B' line up.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
import pandas as pd
import scipy.sparse as sp
from .connectome import Connectome, sha256_file

SIDES = ("left", "right")


@dataclass
class Brain:
    name: str
    con: Connectome
    cell_type: np.ndarray           # (N,) str, '' = untyped
    side: np.ndarray                # (N,) 0 = left, 1 = right, -1 = centre / unknown
    sensory: np.ndarray             # (N,) bool
    w_scale: float = 1.0            # multiplies w_syn (synapse-detection calibration, see calibrate_to)
    info: dict = field(default_factory=dict)

    @property
    def n(self) -> int:
        return self.con.n

    def weights(self, w_syn: float, dtype=np.float64):
        return self.con.weights(w_syn * self.w_scale, dtype)

    # ---- loaders ---------------------------------------------------------------------------------------
    @classmethod
    def flywire(cls, data_dir, annot_tsv, version: str = "783") -> "Brain":
        from .annotations import Annotations
        d = Path(data_dir)
        # the Shiu et al. repository names its v630 files differently from its v783 files
        files = {"630": ("2023_03_23_completeness_630_final.csv", "2023_03_23_connectivity_630_final.parquet")}.get(
            str(version), (f"Completeness_{version}.csv", f"Connectivity_{version}.parquet"))
        con = Connectome.from_shiu_files(d / files[0], d / files[1])
        ann = Annotations.load(annot_tsv, con); t = ann.table
        ct = t["cell_type"].fillna("").astype(str).values
        info = dict(dataset=f"FlyWire v{version} (Shiu et al. files), annotations Schlegel et al.", cell_class=t["cell_class"].fillna("").astype(str).values,
                    cell_sub_class=t["cell_sub_class"].fillna("").astype(str).values)
        return cls(f"flywire{version}", con, ct, ann.side(), (t["super_class"] == "sensory").values, 1.0, info)

    @classmethod
    def malecns_prebuilt(cls, folder, drop_vnc: bool = True) -> "Brain":
        """Male CNS v1.0 from the network files published by the brainfly project (MIT code, CC BY 4.0 data):
        weights.npz holds signed synapse counts divided by each neuron's total input; integer counts are
        recovered here only up to a factor common to all inputs of a neuron, which that division erases.
        KNOWN DEFECT: against the official files 763 of 21,884,935 connections come out too small (380 postsynaptic
        neurons).  Use the official files for anything that is reported (docs/analysis_plan_official_rerun.md).
        Signs follow that build: GABA, glutamate and histamine consensus transmitters are inhibitory.
        Cell type = the FlyWire-matched type where the male CNS annotations give one, else the male type.
        With drop_vnc the nerve-cord neurons are removed so the model covers what FlyWire covers (brain + optic lobes,
        with ascending axons left without their cord inputs)."""
        folder = Path(folder)
        b = np.load(folder / "brain.npz", allow_pickle=False)
        W = sp.load_npz(folder / "weights.npz").tocsr()                 # rows postsynaptic
        n = W.shape[0]; ip = W.indptr; d = np.abs(W.data).astype(np.float64)
        rows = np.repeat(np.arange(n), np.diff(ip)); nz = np.flatnonzero(np.diff(ip) > 0)
        inv_min = np.zeros(n); inv_min[nz] = 1.0 / np.minimum.reduceat(d, ip[:-1][nz])
        total = np.zeros(n); pending = nz
        for k in range(1, 200):                                         # row total = k / (smallest weight), smallest k that makes every entry an integer
            tk = np.zeros(n); tk[pending] = np.rint(k * inv_min[pending])
            m = np.isin(rows, pending); c = d[m] * tk[rows[m]]
            bad = np.zeros(n, bool); np.logical_or.at(bad, rows[m], np.abs(c - np.rint(c)) > 0.02)
            good = pending[~bad[pending]]; total[good] = tk[good]; pending = pending[bad[pending]]
            if len(pending) == 0:
                break
        if len(pending):
            raise ValueError(f"could not recover integer synapse counts for {len(pending)} neurons")
        cnt = np.rint(d * total[rows]).astype(np.int32) * np.sign(W.data).astype(np.int32)
        C = sp.csr_matrix((cnt, (W.indices, rows)), shape=(n, n), dtype=np.int32)       # rows presynaptic
        sc = b["superclass"].astype(str)
        keep = np.ones(n, bool)
        if drop_vnc:
            keep = ~(np.char.startswith(sc, "vnc") | (sc == "ENS"))
        ki = np.flatnonzero(keep); C = C[ki][:, ki].tocsr(); C.sort_indices()
        prov = dict(source="github.com/joshuabradley012/brainfly release brain-v2 (built from MaleCNS v1.0 flat files, minconf 0.5)",
                    sha256_brain=sha256_file(folder / "brain.npz"), sha256_weights=sha256_file(folder / "weights.npz"),
                    drop_vnc=drop_vnc, n_neurons=int(len(ki)), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=b["ids"][ki].astype(np.int64), counts=C, provenance=prov)
        side = pd.Series(b["side"][ki].astype(str)).map({"L": 0, "R": 1}).fillna(-1).astype(int).values
        info = dict(dataset="MaleCNS v1.0 (Berg et al. 2026), via brainfly prebuilt files", superclass=sc[ki])
        return cls("malecns1.0", con, b["cell_type"][ki].astype(str), side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    @classmethod
    def malecns_official(cls, raw_dir, drop_vnc: bool = True) -> "Brain":
        """Male CNS v1.0 from the official flat files (minconf 0.5): body annotations, consensus transmitters and
        connection weights, read directly, so the synapse counts are the published integers.
        Same rules as malecns_prebuilt, and the same result except for the connection counts that route cannot
        recover (tests/test_malecns_official.py): neurons = annotated bodies with a superclass; GABA, glutamate and
        histamine consensus transmitters inhibitory, everything else excitatory; cell type = flywireType where
        given, else type; side = somaSide where given, else rootSide; drop_vnc removes superclass vnc* and ENS."""
        import pyarrow.feather as feather
        raw = Path(raw_dir)
        f_ann = raw / "body-annotations-male-cns-v1.0-minconf-0.5.feather"
        f_nt = raw / "body-neurotransmitters-male-cns-v1.0.feather"
        f_w = raw / "connectome-weights-male-cns-v1.0-minconf-0.5.feather"
        nodes = feather.read_table(f_ann, columns=["bodyId", "superclass", "flywireType", "type", "somaSide", "rootSide"]).to_pandas()
        nodes = nodes[nodes["superclass"].fillna("") != ""].drop_duplicates("bodyId").sort_values("bodyId").set_index("bodyId")
        ids = nodes.index.to_numpy(np.int64); n = len(ids)
        nt = feather.read_table(f_nt, columns=["body", "consensus_nt"]).to_pandas()
        nt = nt.drop_duplicates("body").set_index("body")["consensus_nt"].reindex(ids).fillna("unclear").str.lower()
        sign = np.where(nt.str.contains("gaba|glutamate|histamine").to_numpy(dtype=bool), -1, 1).astype(np.int32)
        tab = feather.read_table(f_w, columns=["body_pre", "body_post", "weight"], memory_map=True)
        pre, post, w = (tab.column(c).to_numpy() for c in ("body_pre", "body_post", "weight"))
        ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
        ok = (ids[ip] == pre) & (ids[iq] == post)                        # both ends are annotated bodies
        C = sp.csr_matrix((w[ok].astype(np.int32) * sign[ip[ok]], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32)   # rows presynaptic
        del tab, pre, post, w, ip, iq, ok
        sc = nodes["superclass"].astype(str).to_numpy(dtype=str)
        keep = np.ones(n, bool)
        if drop_vnc:
            keep = ~(np.char.startswith(sc, "vnc") | (sc == "ENS"))
        ki = np.flatnonzero(keep); C = C[ki][:, ki].tocsr(); C.sort_indices()
        prov = dict(source="MaleCNS v1.0 official flat files (storage.googleapis.com/flyem-male-cns/v1.0/connectome-data/flat-connectome, minconf 0.5)",
                    sha256_annotations=sha256_file(f_ann), sha256_neurotransmitters=sha256_file(f_nt), sha256_weights=sha256_file(f_w),
                    drop_vnc=drop_vnc, n_neurons=int(len(ki)), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=ids[ki], counts=C, provenance=prov)
        side = nodes["somaSide"].combine_first(nodes["rootSide"]).map({"L": 0, "R": 1}).fillna(-1).astype(int).to_numpy()[ki]
        ct = nodes["flywireType"].combine_first(nodes["type"]).fillna("").astype(str).to_numpy(dtype=str)[ki]
        root_side = nodes["rootSide"].map({"L": 0, "R": 1}).fillna(-1).astype(int).to_numpy()[ki]
        info = dict(dataset="MaleCNS v1.0 (Berg et al. 2026), official flat files", superclass=sc[ki], root_side=root_side,
                    raw_type=nodes["type"].fillna("").astype(str).to_numpy(dtype=str)[ki])
        return cls("malecns1.0", con, ct, side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    @classmethod
    def banc(cls, raw_dir, drop_vnc: bool = True, min_count: int = 1) -> "Brain":
        """BANC v888 (Bates, Phelps, Kim, Yang et al. 2026; one adult female, brain and nerve cord) from the two
        compiled tables banc_888_meta.feather and banc_888_edgelist_simple_v2.feather (CC BY 4.0).
        Rules, parallel to the male CNS loader: neurons = rows with a super_class other than glia, trachea or
        not_a_neuron; with drop_vnc only the central brain and optic lobes are kept, plus ascending neurons
        (super_class ascending*, sensory_ascending), as for the male brain; GABA, glutamate and histamine predicted
        transmitters inhibitory, everything else (and no prediction) excitatory; cell type = fafb_cell_type (the
        FlyWire-matched type) where given, else cell_type; side from the side column; sensory = super_class
        containing 'sensory'.  Connections: integer synapse counts as published, at least min_count synapses (the
        FlyWire and male files used here are not thresholded, so the default is 1).
        Known limits (docs/more_animals.md): the optic lobes are not complete, sensory subtypes are annotated more
        finely on one side than on the other, and synapse detection differs several-fold from FlyWire's."""
        import pyarrow.feather as feather
        raw = Path(raw_dir); f_meta = raw / "banc_888_meta.feather"; f_edge = raw / "banc_888_edgelist_simple_v2.feather"
        cols = ["banc_888_id", "super_class", "region", "side", "cell_type", "fafb_cell_type", "neurotransmitter_predicted"]
        m = feather.read_table(f_meta, columns=cols).to_pandas(); s = lambda c: m[c].fillna("").astype(str).to_numpy(dtype=str)
        sc, region = s("super_class"), s("region")
        keep = ~np.isin(sc, ["", "glia", "trachea", "not_a_neuron"])
        if drop_vnc:
            keep &= np.isin(region, ["central_brain", "optic_lobe"]) | np.char.startswith(sc, "ascending") | (sc == "sensory_ascending")
        ids_all = m["banc_888_id"].astype(np.int64).to_numpy(); o = np.argsort(ids_all[keep], kind="stable"); ki = np.flatnonzero(keep)[o]
        ids = ids_all[ki]; n = len(ids); assert len(np.unique(ids)) == n
        nt = s("neurotransmitter_predicted")[ki]; sign = np.where(np.isin(nt, ["gaba", "glutamate", "histamine"]), -1, 1).astype(np.int32)
        e = feather.read_table(f_edge, columns=["pre", "post", "count"]).to_pandas()
        pre, post, w = e["pre"].astype(np.int64).to_numpy(), e["post"].astype(np.int64).to_numpy(), e["count"].to_numpy(); del e
        ip = np.searchsorted(ids, pre); ip[ip == n] = 0; iq = np.searchsorted(ids, post); iq[iq == n] = 0
        ok = (ids[ip] == pre) & (ids[iq] == post) & (w >= min_count) & (pre != post)
        C = sp.csr_matrix((w[ok].astype(np.int32) * sign[ip[ok]], (ip[ok], iq[ok])), shape=(n, n), dtype=np.int32); C.sort_indices()
        prov = dict(source="BANC v888 compiled tables (gs://lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888, CC BY 4.0), v2 synapses",
                    sha256_meta=sha256_file(f_meta), sha256_edgelist=sha256_file(f_edge), drop_vnc=drop_vnc, min_count=min_count,
                    n_neurons=int(n), n_connections=int(C.nnz), n_synapses=int(np.abs(C.data).sum()))
        con = Connectome(ids=ids, counts=C, provenance=prov)
        ft, ct = s("fafb_cell_type")[ki], s("cell_type")[ki]; cell_type = np.where(ft != "", ft, ct).astype(str)
        side = pd.Series(s("side")[ki]).map({"left": 0, "right": 1}).fillna(-1).astype(int).to_numpy()
        info = dict(dataset="BANC v888 (Bates, Phelps, Kim, Yang et al. 2026)", superclass=sc[ki], region=region[ki])
        return cls("banc888", con, cell_type, side, np.char.find(sc[ki], "sensory") >= 0, 1.0, info)

    # ---- groups ----------------------------------------------------------------------------------------
    def group_matrix(self, types: np.ndarray, which: str = "all"):
        """P (N, 2T): neuron -> (type, side) group, columns ordered type*2 + side.  which: all | readout | sensory.
        Returns (P, n_per_group)."""
        lut = {t: i for i, t in enumerate(types)}
        code = np.array([lut.get(t, -1) for t in self.cell_type])
        ok = (code >= 0) & (self.side >= 0)
        if which == "readout": ok &= ~self.sensory
        if which == "sensory": ok &= self.sensory
        i = np.flatnonzero(ok)
        P = sp.csr_matrix((np.ones(len(i)), (i, code[i] * 2 + self.side[i])), shape=(self.n, 2 * len(types)))
        return P, np.asarray(P.sum(0)).ravel()

    def group_wiring(self, types: np.ndarray):
        """Signed synapse totals between (type, side) groups, in units of the reference synapse (w_scale applied)."""
        P, n = self.group_matrix(types, "all")
        return (P.T @ self.con.counts.astype(float) @ P).tocsr() * self.w_scale, n

    def sensory_channels(self, min_per_side: int = 5) -> dict:
        """{type: (left idx, right idx)} for sensory cell types with at least min_per_side neurons on each side."""
        out = {}
        s = pd.DataFrame(dict(t=self.cell_type, side=self.side, i=np.arange(self.n)))[self.sensory & (self.cell_type != "") & (self.side >= 0)]
        for t, g in s.groupby("t"):
            l, r = g.i.values[g.side.values == 0], g.i.values[g.side.values == 1]
            if len(l) >= min_per_side and len(r) >= min_per_side:
                out[str(t)] = (l, r)
        return out

    def mean_input(self, types: np.ndarray):
        """Mean number of input synapses per neuron (unsigned, raw counts) for each type, readout neurons only; NaN if absent."""
        tot = np.asarray(abs(self.con.counts).sum(0)).ravel().astype(float)
        lut = {t: i for i, t in enumerate(types)}
        code = np.array([lut.get(t, -1) for t in self.cell_type]); ok = (code >= 0) & ~self.sensory
        s = np.bincount(code[ok], weights=tot[ok], minlength=len(types)); k = np.bincount(code[ok], minlength=len(types))
        return np.where(k > 0, s / np.maximum(k, 1), np.nan)

    def calibrate_to(self, ref: "Brain", types: np.ndarray) -> float:
        """Set w_scale so that a typical neuron receives as much total synaptic weight as its counterpart in `ref`:
        w_scale = median over shared types of (ref mean input synapses) / (own mean input synapses).
        Uses wiring only; corrects for the two datasets detecting different numbers of synapses per contact."""
        a, b = ref.mean_input(types), self.mean_input(types)
        m = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
        self.w_scale = float(np.median(a[m] / b[m]))
        self.info["calibration"] = dict(reference=ref.name, n_types=int(m.sum()), w_scale=self.w_scale,
                                        iqr=[float(np.quantile(a[m] / b[m], q)) for q in (0.25, 0.75)])
        return self.w_scale


def shared_types(*brains: Brain) -> np.ndarray:
    """Cell types that have at least one non-sensory neuron on each side in every brain (sorted)."""
    sets = []
    for b in brains:
        ok = (b.cell_type != "") & ~b.sensory
        l = set(b.cell_type[ok & (b.side == 0)]); r = set(b.cell_type[ok & (b.side == 1)])
        sets.append(l & r)
    return np.array(sorted(set.intersection(*sets)))


def frame_order(n_types: int, stim_side: int) -> np.ndarray:
    """Column order that turns [type*2 + side] into [stimulated side | other side]."""
    a = np.arange(n_types) * 2
    return np.concatenate([a + stim_side, a + 1 - stim_side])
>>>>>>> worktree-agent-a19071972d34ca292
