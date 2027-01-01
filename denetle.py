"""Proje klasöründe çalıştırın. Görüntüleri veya çalışma verilerini değiştirmez."""

import ast
from pathlib import Path
import sys
import nbformat
import pandas as pd


KOK = Path(__file__).resolve().parent


def oku(f):
    return pd.read_csv(KOK / f, dtype={"sequence": str}, float_precision="round_trip")


def kontrol(etap):
    for ad in ["UNet_Starter.ipynb", "main.ipynb"]:
        nb = nbformat.read(KOK / ad, as_version=4)
        nbformat.validate(nb)
        for i, hucre in enumerate(nb.cells):
            if hucre.cell_type == "code":
                ast.parse(hucre.source)
                assert not hucre.outputs, f"{ad} hücre {i} çıktı içeriyor"
            assert not hucre.get("attachments"), f"{ad} hücre {i} gömülü ek içeriyor"
    envanter = Path("envanter")
    d = oku(envanter / "split.csv")
    assert d.shape[0] == 184 and set(d.sequence) == {"01", "02"}
    assert not d.duplicated(["sequence", "frame"]).any()
    assert d.split.value_counts().to_dict() == {
        "train": 98,
        "val": 32,
        "test": 34,
        "buffer": 20,
    }
    assert (d.tra == 1).all()
    assert d[d.split == "test"].groupby("sequence").gt.sum().tolist() == [11, 1]
    assert len(oku(envanter / "midterm_overlap.csv")) == 30
    print("Kaynak ve envanter kontrolleri geçti.")
    if etap == "kaynak":
        return
    pd.testing.assert_frame_equal(d, oku("deneyler/envanter/split.csv"))
    p = oku("deneyler/predictions.csv")
    assert not p.duplicated(["method", "sequence", "frame", "exp", "obj"]).any()
    assert p.pred.isin([-1, 0, 1]).all()
    assert (p.sequence.astype(int) - 1 == p.target).all()
    assert set(p.split) == {"val", "test"}
    assert set(p.method) == {"A", "B"}
    assert set(p.exp) == {f"D{j:02}" for j in range(1, 17)}
    assert len(p.groupby(["method", "exp", "split"])) == 64
    assert p.merge(d, on=["sequence", "frame", "split"], how="inner").shape[0] == len(p)
    assert p.loc[p.exp == "D15", ["d0", "d1"]].notna().all().all()
    votes = p[p.exp == "D16"]
    assert len(votes) == 132
    assert votes[["n0", "n1"]].notna().all().all()
    for r in votes.itertuples():
        g = p[
            (p.method == r.method)
            & (p.exp == "D15")
            & (p.sequence == r.sequence)
            & (p.frame == r.frame)
        ]
        assert (r.n0, r.n1) == ((g.pred == 0).sum(), (g.pred == 1).sum())
        expected = (
            -1
            if len(g) == 0
            else (int(r.n1 > r.n0) if r.n1 != r.n0 else int(g.d1.mean() < g.d0.mean()))
        )
        assert expected == r.pred
    print("Tahmin ve oy kontrolleri geçti.")
    if etap == "tahmin":
        assert not (KOK / "sonuclar/siniflandirma/metrics.csv").exists(), "İlk aşamada test metriği bulunmamalı."
        return
    met = oku("sonuclar/siniflandirma/metrics.csv")
    assert len(met) == 64 and not met.duplicated(["method", "exp", "split"]).any()
    for r in met.itertuples():
        g = p[(p.method == r.method) & (p.exp == r.exp) & (p.split == r.split)]
        assert len(g) == r.n0 + r.n1
        assert abs((g.target == g.pred).mean() - r.accuracy) < 1e-9
        if r.n0 * r.n1:
            dd = sum((g[g.target == i].pred == i).mean() for i in (0, 1)) / 2
            assert abs(dd - r.balanced) < 1e-9
    assert len(oku("sonuclar/segmentasyon/segmentation.csv")) == 328
    print("Ölçüm ve örnek sayısı kontrolleri geçti.")


if __name__ == "__main__":
    etap = sys.argv[1] if len(sys.argv) > 1 else "kaynak"
    assert etap in ("kaynak", "tahmin", "olcum")
    kontrol(etap)
