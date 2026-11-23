"""1단계 물리화학 필터를 임의의 분자 목록에 적용해 **후보별 판정 근거**를 남긴다.

`07_physchem_filter.py` 는 142만 개를 통과시키는 것이 목적이라 탈락 사유를 집계만
하고 분자별로는 버린다. 과제는 "후보별 위반 수와 제외 이유가 파일에 남았는가"를
확인하므로(W13 9·12·24쪽), 같은 `screen()` 함수를 재사용해 분자별 한 행을 쓴다.

**판정 로직을 다시 구현하지 않고 07_physchem_filter.screen 을 그대로 불러 쓴다.**
두 경로가 갈라지면 같은 분자에 다른 판정이 나올 수 있기 때문이다.

출력 열
    chembl_id, status(pass/filtered), reason, mw, logp, hbd, hba, tpsa, rotb, heavy,
    lipinski_violations, smiles

`reason` 은 처음 걸린 사유 하나다 (필터는 순서대로 적용하고 걸리면 멈춘다).
`lipinski_violations` 는 Ro5 네 기준의 초과 개수이며, 탈락 여부와 별개로 늘 계산한다
(걸러지기 전에 멈춘 분자는 빈 값).

사용법 (저장소 루트 cdk2/ 에서)
    python scripts/07b_filter_audit.py \
        --input experiment/01_chembl_cdk2_activity.csv \
        --id-col molecule_chembl_id --smiles-col canonical_smiles \
        --out experiment/07_filter/07_filter_audit_labeled.csv
"""

import argparse
import csv
import importlib.util
import io
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_filter_module():
    """07_physchem_filter.py 는 숫자로 시작해 import 문으로 못 불러온다."""
    path = os.path.join(HERE, "07_physchem_filter.py")
    spec = importlib.util.spec_from_file_location("physchem_filter", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def lipinski_violations(mw, logp, hbd, hba):
    """Ro5 네 기준의 초과 개수. 탈락 여부와 별개로 보고용으로 센다."""
    return sum((mw > 500.0, logp > 5.0, hbd > 5, hba > 10))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--id-col", default="molecule_chembl_id")
    ap.add_argument("--smiles-col", default="canonical_smiles")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    fm = load_filter_module()

    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors

    src = args.input if os.path.isabs(args.input) else os.path.join(ROOT, args.input)
    dst = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    os.makedirs(os.path.dirname(dst), exist_ok=True)

    counts = Counter()
    with io.open(src, encoding="utf-8") as f, io.open(dst, "w", encoding="utf-8", newline="") as g:
        w = csv.writer(g)
        w.writerow(["chembl_id", "status", "reason", "mw", "logp", "hbd", "hba",
                    "tpsa", "rotb", "heavy", "lipinski_violations", "smiles"])

        for r in csv.DictReader(f):
            cid, smi = r[args.id_col], r[args.smiles_col]
            row, reason = fm.screen((cid, smi))
            counts["total"] += 1

            if reason is None:
                # row = (cid, smiles, mw, logp, hbd, hba, tpsa, rotb, heavy)
                _, smi_out, mw, logp, hbd, hba, tpsa, rotb, heavy = row
                counts["pass"] += 1
                w.writerow([cid, "pass", "", mw, logp, hbd, hba, tpsa, rotb, heavy,
                            lipinski_violations(mw, logp, hbd, hba), smi_out])
                continue

            counts["filtered"] += 1
            counts["reason:" + reason] += 1

            # 탈락한 분자도 가능한 범위까지 성질을 적는다. 파싱 실패면 빈 값이다.
            mol = Chem.MolFromSmiles(smi)
            if mol is None:
                w.writerow([cid, "filtered", reason, "", "", "", "", "", "", "", "", smi])
                continue
            frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=False)
            if len(frags) > 1:
                mol = max(frags, key=lambda m: m.GetNumHeavyAtoms())
                try:
                    Chem.SanitizeMol(mol)
                except Exception:
                    w.writerow([cid, "filtered", reason, "", "", "", "", "", "", "", "", smi])
                    continue
            try:
                mw = round(Descriptors.MolWt(mol), 2)
                logp = round(Descriptors.MolLogP(mol), 3)
                hbd = rdMolDescriptors.CalcNumHBD(mol)
                hba = rdMolDescriptors.CalcNumHBA(mol)
                tpsa = round(rdMolDescriptors.CalcTPSA(mol), 2)
                rotb = rdMolDescriptors.CalcNumRotatableBonds(mol)
                heavy = mol.GetNumHeavyAtoms()
                viol = lipinski_violations(mw, logp, hbd, hba)
            except Exception:
                mw = logp = hbd = hba = tpsa = rotb = heavy = viol = ""
            w.writerow([cid, "filtered", reason, mw, logp, hbd, hba, tpsa, rotb, heavy,
                        viol, Chem.MolToSmiles(mol)])

    stats = dict(counts)
    stats_path = os.path.splitext(dst)[0] + "_counts.json"
    with io.open(stats_path, "w", encoding="utf-8") as g:
        json.dump(stats, g, indent=1, ensure_ascii=False)

    print("입력:", src)
    print("출력:", dst)
    print("집계:", stats_path)
    for k, v in counts.most_common():
        print("  %-22s %6d" % (k, v))


if __name__ == "__main__":
    main()
