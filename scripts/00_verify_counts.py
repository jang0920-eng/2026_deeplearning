"""experiment/00_counts.csv 의 모든 행을 원본 파일과 대조한다.

00_counts.csv 는 집계본이고 근거는 각 행의 `source` 가 가리키는 원본 파일이다.
이 스크립트는 그 둘이 어긋나지 않았는지를 기계로 확인한다.

사용법 (저장소 루트 cdk2/ 에서):
    python scripts/00_verify_counts.py

종료 코드 0 이면 전부 일치, 1 이면 불일치가 있다.
불일치가 있으면 보고서를 생성하지 않는다 (skill/screening-report/SKILL.md §2).

source 표기
    경로:키.하위키   → JSON 을 읽어 그 키의 값과 비교한다
    경로             → CSV 의 데이터 행 수와 비교한다
    n = PENDING      → 아직 돌리지 않은 단계. 비교하지 않고 따로 보고한다
"""

import csv
import io
import json
import os
import sys

# Windows 에서 출력을 파일로 리다이렉트하면 Python 이 locale 인코딩(cp949)으로 쓴다.
# 채점자가 결과를 파일로 남길 수 있으므로 utf-8 로 고정한다.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COUNTS = os.path.join(ROOT, "experiment", "00_counts.csv")

# 행 수를 그대로 세지 않고 따로 세어야 하는 CSV
SPECIAL = {
    # 도킹은 입력 행을 모두 남기고 실패한 행은 vina_top 이 비어 있다
    "experiment/11_docking/11_docking_results.csv":
        lambda rows: sum(1 for r in rows if r.get("vina_top") not in (None, "", "nan")),
    "experiment/17_docking_generated/17_docking_results.csv":
        lambda rows: sum(1 for r in rows if r.get("vina_top") not in (None, "", "nan")),
}


def dig(obj, dotted_key):
    for part in dotted_key.split("."):
        obj = obj[part]
    return obj


def main():
    if not os.path.exists(COUNTS):
        print("00_counts.csv 가 없다:", COUNTS)
        return 1

    mismatches = []
    pending = []
    checked = 0

    with io.open(COUNTS, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            stage, n, source = row["stage"], row["n"], row["source"]
            path, _, key = source.partition(":")
            full = os.path.join(ROOT, path.replace("/", os.sep))

            if not os.path.exists(full):
                mismatches.append((stage, n, "원본 파일 없음", source))
                continue

            if n == "PENDING":
                pending.append((stage, source))
                continue

            if key:
                with io.open(full, encoding="utf-8") as g:
                    got = dig(json.load(g), key)
            else:
                with io.open(full, encoding="utf-8") as g:
                    rows = list(csv.DictReader(g))
                got = SPECIAL.get(path, len)(rows)

            checked += 1
            if str(got) != n:
                mismatches.append((stage, n, got, source))
            else:
                print("OK   %9s  %s" % (n, stage))

    for stage, source in pending:
        print("PEND            %s  (%s)" % (stage, source))

    print("")
    if mismatches:
        print("불일치 %d 건 — 보고서를 생성하지 않는다." % len(mismatches))
        for stage, want, got, source in mismatches:
            print("  %s" % stage)
            print("    00_counts.csv = %s / 원본 = %s" % (want, got))
            print("    원본: %s" % source)
        return 1

    print("%d 개 항목 전부 원본과 일치한다." % checked)
    if pending:
        print("PENDING %d 건은 아직 돌리지 않은 단계이고, 보고서에서 그 내용을 쓰지 않는다."
              % len(pending))
    return 0


if __name__ == "__main__":
    sys.exit(main())
