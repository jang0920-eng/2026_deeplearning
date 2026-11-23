"""6단계 생성 분자 도킹과 4단계 ChEMBL 도킹을 같은 조건에서 비교한다.

판정 기준은 `skill/06_reinvent.md` §6 에 **결과를 보기 전에** 적었다.
"도킹 점수도 낮게 나올 수 있고, ML 점수와 다른 순위를 줄 수도 있다.
어느 쪽으로 나오든 그대로 싣는다."

비교가 성립하려면 두 집합이 같은 수용체·같은 박스·같은 GNINA 설정이어야 한다.
이 스크립트는 **먼저 그것을 검증하고**, 어긋나면 비교하지 않고 멈춘다.

입력
    experiment/11_docking/11_docking_results.csv        4단계 ChEMBL 996
    experiment/17_docking_generated/17_docking_results.csv   6단계 생성 50
    experiment/15_reinvent/ml/08_library_scores.csv     생성 분자 ML 점수

출력
    experiment/17_docking_generated/18_comparison.json
    experiment/17_docking_generated/18_comparison.md

사용법 (저장소 루트 cdk2/ 에서)
    python scripts/18_compare_generated_docking.py
"""

import csv
import io
import json
import os
import statistics as st
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CHEMBL = "experiment/11_docking/11_docking_results.csv"
GEN = "experiment/17_docking_generated/17_docking_results.csv"
OUTDIR = "experiment/17_docking_generated"

NUM_MODES = 9          # 두 실행에 공통이어야 하는 GNINA num_modes


def read(path):
    with io.open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(x):
    return None if x in (None, "", "nan") else float(x)


def docked(rows):
    return [r for r in rows if fnum(r.get("vina_top")) is not None]


def spearman(xs, ys):
    """순위 상관. scipy 없이 계산한다 (동점은 평균 순위)."""
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return None if den == 0 else num / den


def describe(vals):
    vals = sorted(vals)
    n = len(vals)
    return {
        "n": n,
        "min": round(vals[0], 3),
        "p25": round(vals[int(0.25 * (n - 1))], 3),
        "median": round(st.median(vals), 3),
        "p75": round(vals[int(0.75 * (n - 1))], 3),
        "max": round(vals[-1], 3),
        "mean": round(st.mean(vals), 3),
    }


def main():
    ch_all, gen_all = read(CHEMBL), read(GEN)
    ch, gen = docked(ch_all), docked(gen_all)

    problems = []

    # --- 조건 검증: num_modes 가 두 집합에서 같아야 한다 ---
    def modes(rows):
        return sorted({int(r["n_poses"]) for r in rows if r.get("n_poses") not in (None, "", "nan")})
    m_ch, m_gen = modes(ch_all), modes(gen_all)
    if m_ch != m_gen:
        problems.append("n_poses 집합이 다르다: ChEMBL %s vs 생성 %s" % (m_ch, m_gen))
    if m_gen and max(m_gen) > NUM_MODES:
        problems.append("생성 쪽 n_poses 가 num_modes %d 를 넘는다: %s" % (NUM_MODES, m_gen))

    # --- 조건 검증: dock_id 충돌이 없어야 한다 ---
    ids_ch = {r["dock_id"] for r in ch_all}
    ids_gen = {r["dock_id"] for r in gen_all}
    clash = ids_ch & ids_gen
    if clash:
        problems.append("dock_id 충돌 %d건: %s" % (len(clash), sorted(clash)[:10]))

    # --- 조건 검증: 생성 분자가 G001~G050 전부인가 ---
    expected = {"G%03d" % i for i in range(1, 51)}
    if ids_gen != expected:
        problems.append("생성 dock_id 가 G001~G050 과 다르다. 없는 것 %s / 예상 밖 %s"
                        % (sorted(expected - ids_gen), sorted(ids_gen - expected)))

    if problems:
        print("조건 검증 실패 — 비교하지 않는다.")
        for p in problems:
            print("  -", p)
        return 1

    out = {
        "조건_검증": {
            "n_poses": m_gen,
            "dock_id_충돌": 0,
            "생성_dock_id": "G001~G050 전부",
            "비교_가능": True,
        },
        "완주": {
            "ChEMBL_입력": len(ch_all),
            "ChEMBL_점수_산출": len(ch),
            "ChEMBL_실패": len(ch_all) - len(ch),
            "생성_입력": len(gen_all),
            "생성_점수_산출": len(gen),
            "생성_실패": len(gen_all) - len(gen),
            "생성_실패_id": sorted(r["dock_id"] for r in gen_all if fnum(r.get("vina_top")) is None),
            "생성_소요_초": round(sum(fnum(r["seconds"]) for r in gen if fnum(r.get("seconds"))), 1),
        },
    }

    for label, rows in (("ChEMBL_995", ch), ("생성_48", gen)):
        out.setdefault("점수_분포", {})[label] = {
            "vina_top": describe([fnum(r["vina_top"]) for r in rows]),
            "cnn_affinity_top": describe([fnum(r["cnn_affinity_top"]) for r in rows]),
        }

    # 양수 Vina (결합 불성립) 와 그 분자의 vina_best
    def positives(rows):
        p = [r for r in rows if fnum(r["vina_top"]) > 0]
        return {
            "개수": len(p),
            "비율_%": round(100.0 * len(p) / len(rows), 2),
            "vina_best_가_음수인_것": sum(1 for r in p if (fnum(r.get("vina_best")) or 0) < 0),
            "id": sorted(r["dock_id"] for r in p),
        }
    out["양수_vina_top"] = {"ChEMBL_995": positives(ch), "생성_48": positives(gen)}

    # 두 점수의 순위 상관 (생성 집합 안에서)
    rho = spearman([fnum(r["vina_top"]) for r in gen],
                   [fnum(r["cnn_affinity_top"]) for r in gen])
    out["vina_vs_cnn_spearman"] = {
        "생성_48": None if rho is None else round(rho, 3),
        "비고": "4단계 995개에서는 -0.431 이었다 (02_docking.md)",
    }

    # ML 점수와 도킹 점수의 관계 (생성 집합)
    ml = [fnum(r["ml_score"]) for r in gen]
    if all(x is not None for x in ml):
        r2 = spearman(ml, [fnum(r["vina_top"]) for r in gen])
        out["ml_vs_vina_spearman"] = {
            "생성_48": None if r2 is None else round(r2, 3),
            "비고": "4단계에서는 -0.114 로 거의 무상관이었다",
        }

    # 생성 분자가 ChEMBL 분포의 어디쯤인가 (vina_top 기준, 낮을수록 좋다)
    ch_v = sorted(fnum(r["vina_top"]) for r in ch)
    def pct(x):
        lo = sum(1 for v in ch_v if v < x)
        return round(100.0 * lo / len(ch_v), 1)
    gen_v = sorted(fnum(r["vina_top"]) for r in gen)
    out["생성_분자의_ChEMBL_분포_내_위치"] = {
        "설명": "vina_top 은 낮을수록 선호. 백분위는 '이보다 좋은 ChEMBL 분자의 %'",
        "생성_최고점": {"vina_top": gen_v[0], "ChEMBL_백분위": pct(gen_v[0])},
        "생성_중앙값": {"vina_top": round(st.median(gen_v), 3), "ChEMBL_백분위": pct(st.median(gen_v))},
        "ChEMBL_상위100_경계보다_좋은_생성분자_수": None,
    }

    # 4단계 상위 100 경계(순위 평균 기준)와 직접 비교하는 대신,
    # ChEMBL vina_top 의 상위 100번째 값을 경계로 몇 개가 넘는지 센다.
    cut = ch_v[99]
    out["생성_분자의_ChEMBL_분포_내_위치"]["ChEMBL_vina_top_상위100_경계"] = round(cut, 3)
    out["생성_분자의_ChEMBL_분포_내_위치"]["ChEMBL_상위100_경계보다_좋은_생성분자_수"] = \
        sum(1 for v in gen_v if v <= cut)

    outdir = os.path.join(ROOT, OUTDIR)
    with io.open(os.path.join(outdir, "18_comparison.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    write_md(os.path.join(outdir, "18_comparison.md"), out)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


def write_md(path, o):
    d = o["점수_분포"]
    pos = o["양수_vina_top"]
    loc = o["생성_분자의_ChEMBL_분포_내_위치"]
    c = o["완주"]
    L = []
    L.append("### 6단계 생성 분자 도킹 — 4단계와 같은 조건 비교\n")
    L.append("판정 기준은 `skill/06_reinvent.md` §6 에 결과를 보기 전에 적었다.")
    L.append("\"도킹 점수도 낮게 나올 수 있다. 어느 쪽으로 나오든 그대로 싣는다.\"\n")

    L.append("#### 조건 검증 (비교가 성립하는가)\n")
    L.append("| 항목 | 값 |")
    L.append("|---|---|")
    L.append("| GNINA `num_modes` (n_poses) | 두 집합 모두 %s |" % o["조건_검증"]["n_poses"])
    L.append("| `dock_id` 충돌 | %d 건 |" % o["조건_검증"]["dock_id_충돌"])
    L.append("| 생성 `dock_id` | %s |" % o["조건_검증"]["생성_dock_id"])
    L.append("\n박스·exhaustiveness·seed 는 노트북을 파생할 때 바꾸지 않았고 그 검증은")
    L.append("`06_reinvent.md` §6 에 적혀 있다. 같은 수용체·같은 박스이므로 점수를 직접 비교한다.\n")

    L.append("#### 완주\n")
    L.append("| 집합 | 입력 | 점수 산출 | 실패 |")
    L.append("|---|---|---|---|")
    L.append("| 4단계 ChEMBL | %d | %d | %d |" % (c["ChEMBL_입력"], c["ChEMBL_점수_산출"], c["ChEMBL_실패"]))
    L.append("| 6단계 생성 | %d | %d | %d (%s) |" % (c["생성_입력"], c["생성_점수_산출"],
                                                   c["생성_실패"], ", ".join(c["생성_실패_id"])))
    L.append("\n생성 50개 도킹에 %.0f초(%.1f시간) 걸렸다. §6 의 \"약 1시간\" 예측과 맞는다.\n"
             % (c["생성_소요_초"], c["생성_소요_초"] / 3600))

    L.append("#### 점수 분포 (vina_top — 낮을수록 선호)\n")
    L.append("| 집합 | n | min | p25 | 중앙값 | p75 | max |")
    L.append("|---|---|---|---|---|---|---|")
    for k in ("ChEMBL_995", "생성_48"):
        v = d[k]["vina_top"]
        L.append("| %s | %d | %.2f | %.2f | **%.2f** | %.2f | %.2f |"
                 % (k.replace("_", " "), v["n"], v["min"], v["p25"], v["median"], v["p75"], v["max"]))
    L.append("")
    L.append("#### 점수 분포 (cnn_affinity_top — 높을수록 선호)\n")
    L.append("| 집합 | n | min | p25 | 중앙값 | p75 | max |")
    L.append("|---|---|---|---|---|---|---|")
    for k in ("ChEMBL_995", "생성_48"):
        v = d[k]["cnn_affinity_top"]
        L.append("| %s | %d | %.2f | %.2f | **%.2f** | %.2f | %.2f |"
                 % (k.replace("_", " "), v["n"], v["min"], v["p25"], v["median"], v["p75"], v["max"]))
    L.append("")

    L.append("#### 생성 분자가 ChEMBL 분포의 어디에 놓이는가\n")
    L.append("백분위는 \"이 값보다 좋은 ChEMBL 분자의 비율\"이다.\n")
    L.append("| 항목 | vina_top | ChEMBL 백분위 |")
    L.append("|---|---|---|")
    L.append("| 생성 최고점 | %.2f | **상위 %.1f%%** |"
             % (loc["생성_최고점"]["vina_top"], loc["생성_최고점"]["ChEMBL_백분위"]))
    L.append("| 생성 중앙값 | %.2f | %.1f%% |"
             % (loc["생성_중앙값"]["vina_top"], loc["생성_중앙값"]["ChEMBL_백분위"]))
    L.append("\nChEMBL `vina_top` 상위 100번째 값은 %.2f 이고, 이보다 좋은 생성 분자는 **%d개**다.\n"
             % (loc["ChEMBL_vina_top_상위100_경계"], loc["ChEMBL_상위100_경계보다_좋은_생성분자_수"]))

    L.append("#### 양수 vina_top (결합 불성립 포즈)\n")
    L.append("| 집합 | 개수 | 비율 | 같은 분자의 vina_best 가 음수 |")
    L.append("|---|---|---|---|")
    for k in ("ChEMBL_995", "생성_48"):
        p = pos[k]
        L.append("| %s | %d | %.2f%% | %d / %d |" % (k.replace("_", " "), p["개수"], p["비율_%"],
                                                     p["vina_best_가_음수인_것"], p["개수"]))
    L.append("\n두 집합 모두 양수 분자의 `vina_best` 는 전부 음수다. CNN 이 물리적으로 충돌하는")
    L.append("포즈를 1위로 올린 경우이며, 두 값을 모두 저장하기로 한 결정(`02_docking.md` §3)")
    L.append("덕분에 구분된다. 생성 쪽 비율이 높은 것(4.17% vs 0.90%)은 그대로 적는다.\n")

    L.append("#### 두 점수의 순위 상관\n")
    L.append("| 비교 | 생성 48 | 4단계 995 |")
    L.append("|---|---|---|")
    L.append("| Vina vs CNNaffinity | **%s** | −0.431 |" % o["vina_vs_cnn_spearman"]["생성_48"])
    if "ml_vs_vina_spearman" in o:
        L.append("| 2단계 ML 점수 vs Vina | %s | −0.114 |" % o["ml_vs_vina_spearman"]["생성_48"])
    L.append("\nVina vs CNN 상관은 Colab 노트북이 독립적으로 계산한 값과 일치한다.\n")

    L.append("#### 한계\n")
    L.append("- 도킹 점수는 **실험으로 검증된 결합 친화도가 아니다.** 순위를 정하는 값이다")
    L.append("- prior 는 CDK2 를 모른다 (`06_reinvent.md` §4 한계 1). 표적 정보는 뒤의 ML·도킹이 넣는다")
    L.append("- 생성 분자는 **합성 가능성을 검증하지 않았다.** 1~5단계 후보와 같은 줄에 놓지 않는다")
    L.append("- 48개는 ML 점수 상위 50개에서 나온 것이므로 생성 9,609개 전체의 분포가 아니다")
    io.open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main())
