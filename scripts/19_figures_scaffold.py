"""
보고서용 그림 — 최종 후보의 원 구조에서 Bemis-Murcko scaffold 를 강조한다.

  fig12_scaffold_highlight.png
      (a) 상위 8개 후보의 2D 구조. scaffold 원자·결합을 색으로 강조한다
      (b) 최종 후보 30개의 scaffold 중복 분포

W13 11쪽 요구("원 구조에서 scaffold 를 강조한 PNG")에 대응한다.
`fig10_candidates.png` 은 구조 격자이고 scaffold 를 강조하지 않는다.

색·서체는 `06_figures.py` 의 것을 그대로 불러 쓴다. 새 색을 만들지 않는다.

**scaffold 가 같다고 활성이 같은 것이 아니다.** 이 그림은 선별된 후보가 서로 다른
골격에서 왔는지를 보이는 것이고, 활성을 주장하는 근거가 아니다.

실행:
    python scripts/19_figures_scaffold.py
"""

import importlib.util
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FINAL = ROOT / "experiment" / "13_admet" / "13_final_candidates.csv"
OUTDIR = ROOT / "experiment" / "06_figures"
N_SHOW = 8


def load_style():
    """06_figures.py 의 스타일·색을 재사용한다 (모듈 이름이 숫자로 시작해 import 불가)."""
    spec = importlib.util.spec_from_file_location("fig06", HERE / "06_figures.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.setup_style()
    return mod


def scaffold_of(mol):
    """Bemis-Murcko scaffold 와 그 원자·결합 인덱스를 원 분자 기준으로 돌려준다.

    MurckoScaffold.GetScaffoldForMol 은 새 분자를 만들어 주므로 원 분자의
    어느 원자가 scaffold 인지는 부분 구조 매칭으로 다시 찾아야 한다.
    """
    from rdkit import Chem
    from rdkit.Chem.Scaffolds import MurckoScaffold

    scaf = MurckoScaffold.GetScaffoldForMol(mol)
    if scaf is None or scaf.GetNumAtoms() == 0:
        return None, [], []
    match = mol.GetSubstructMatch(scaf)
    if not match:
        return scaf, [], []
    atoms = list(match)
    aset = set(atoms)
    bonds = [b.GetIdx() for b in mol.GetBonds()
             if b.GetBeginAtomIdx() in aset and b.GetEndAtomIdx() in aset]
    return scaf, atoms, bonds


def main():
    from rdkit import Chem, RDLogger
    from rdkit.Chem import Draw
    RDLogger.DisableLog("rdApp.*")

    if not FINAL.is_file():
        print("건너뜀: 입력이 없다 —", FINAL)
        return
    S = load_style()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    final = pd.read_csv(FINAL)

    # ---- 30개 전체의 scaffold 집계 (먼저 센다. 그림은 그 결과를 적는다) ----
    smi_to_scaf = {}
    for _, r in final.iterrows():
        m = Chem.MolFromSmiles(r["smiles"])
        if m is None:
            continue
        scaf, _, _ = scaffold_of(m)
        key = Chem.MolToSmiles(scaf) if scaf is not None and scaf.GetNumAtoms() else ""
        smi_to_scaf[r["chembl_id"]] = key
    counts = Counter(smi_to_scaf.values())
    n_mol = len(smi_to_scaf)
    n_scaf = len(counts)
    dup = {k: v for k, v in counts.items() if v > 1}
    print(f"후보 {n_mol}개 / 서로 다른 scaffold {n_scaf}개")
    print(f"2개 이상이 공유하는 scaffold: {len(dup)}개")
    for k, v in sorted(dup.items(), key=lambda x: -x[1]):
        print(f"   {v}개  {k}")

    # ---- (a) 상위 N개의 원 구조에 scaffold 강조 ----
    df = final.head(N_SHOW)
    mols, legends, hl_atoms, hl_bonds = [], [], [], []
    for _, r in df.iterrows():
        m = Chem.MolFromSmiles(r["smiles"])
        if m is None:
            continue
        scaf, atoms, bonds = scaffold_of(m)
        n_ring = scaf.GetRingInfo().NumRings() if scaf is not None else 0
        mols.append(m)
        hl_atoms.append(atoms)
        hl_bonds.append(bonds)
        # RDKit 격자 범례는 두 줄로 쓰면 글자가 겹친다. 한 줄로 쓴다.
        # ⚠ RDKit 범례 글꼴에 한글이 없다. 한글을 넣으면 **글자가 통째로 빠진다**
        #    (1차 생성본에서 "원자"·"고리"가 사라졌다). 범례는 ASCII 로만 쓴다.
        frac = 100.0 * len(atoms) / m.GetNumAtoms()
        legends.append(f"{int(r['final_rank'])}. {r['chembl_id']}     "
                       f"scaffold {len(atoms)}/{m.GetNumAtoms()} atoms ({frac:.0f}%)"
                       f"     {n_ring} rings")
    if not mols:
        print("건너뜀: 그릴 구조가 없다")
        return

    # 강조색은 06_figures.py 의 강조색을 그대로 쓴다. 새 색을 만들지 않는다.
    hl_rgb = matplotlib.colors.to_rgb(S.ORANGE)
    acol = {i: [hl_rgb] for lst in hl_atoms for i in lst}

    ncol = 4
    img = Draw.MolsToGridImage(
        mols, molsPerRow=ncol, subImgSize=(340, 265), legends=legends,
        highlightAtomLists=hl_atoms, highlightBondLists=hl_bonds,
        returnPNG=False)

    # 패널을 하나만 둔다. scaffold 중복은 값이 두 개뿐이라(29종 중 1종만 2개 공유)
    # 막대 그래프로 그리면 그림 한 칸을 쓰고 전달하는 것은 숫자 두 개다.
    # 제목에 숫자로 적는다 — 표·그림으로 중복해서 만들지 않는다는 규칙을 따른다.
    n_share = sum(1 for v in counts.values() if v > 1)
    fig = plt.figure(figsize=(img.width / 150, img.height / 150))
    ax = fig.add_subplot(111)
    ax.imshow(img)
    ax.axis("off")
    ax.set_title(
        f"최종 후보 상위 {len(mols)}개의 원 구조와 Bemis-Murcko scaffold(주황 강조)\n"
        f"후보 {n_mol}개에서 서로 다른 scaffold 가 {n_scaf}개다 "
        f"(둘이 공유하는 scaffold {n_share}개)",
        loc="left", pad=10)

    fig.text(0.0, -0.02,
             "scaffold 는 RDKit MurckoScaffold.GetScaffoldForMol 로 계산했고, "
             "강조 범위는 원 분자에 부분 구조 매칭해 찾았다. "
             "scaffold 가 같다고 활성이 같은 것은 아니다.",
             ha="left", va="top", fontsize=7.8,
             color=S.INK2)

    out = OUTDIR / "fig12_scaffold_highlight.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("저장:", out)


if __name__ == "__main__":
    main()
