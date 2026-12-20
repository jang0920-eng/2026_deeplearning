#!/usr/bin/env python3
"""§1 검산을 먼저 수행하고, 통과하면 docx 보고서를 생성한다.

skill/screening-report/SKILL.md:
- 00_counts.csv source 열의 원본 파일과 대조
- 불일치 있으면 보고서 생성 중단

skill/05_report_prompt.md:
- 본문 11pt, docx
- 섹션별 본문·표·그림 상한 준수, 초과 시 저장 안 함
- 쓸 그림은 experiment/06_figures/ 의 것만
- 반드시 드러나야 하는 것 7개 포함
"""
import os, sys, csv, io, json

# Windows 콘솔(cp949)에서 한글 진행 메시지가 깨져 보이는 것을 막는다 (12/21 추가).
# 깨져도 docx 내용은 멀쩡하다 — python-docx 는 XML 을 UTF-8 로 쓰므로 콘솔과 무관하다.
# 그래도 고치는 이유: 재현하는 사람이 깨진 화면을 보고 "안 돌아간다"고 읽는다.
# 12/21 재현 시험에서 실제로 그런 일이 있었다. 출력이 깨진 것을 데이터 문제로 보고
# 표 23 헤더를 hex 로 덤프하며 파고들다 세션을 다 썼다. 보고서는 정상이었다.
# cp949 로 강제해 실측한 결과: 종료 코드 0, docx 정상 생성, 화면만 깨짐.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COUNTS = os.path.join(ROOT, "experiment", "00_counts.csv")

# ---- §1 검산 ----------------------------------------------------------

EXPECTED = [
    ("ChEMBL 37 배포 파일 전체", "2897819"),
    ("1단계 물리화학 필터 통과", "1423957"),
    ("2단계 ML 점수 산출", "1423956"),
    ("3단계 다양성 선별", "1000"),
    ("4단계 GNINA 도킹", "995"),
    ("5단계 최종 후보", "30"),
    ("6단계 생성 → 신규", "10000 → 9609"),
]

# 검산: 00_counts.csv 각 행을 원본과 대조 (스크립트 로직 재사용)
SPECIAL = {
    "experiment/11_docking/11_docking_results.csv":
        lambda rows: sum(1 for r in rows if r.get("vina_top") not in (None, "", "nan")),
    "experiment/17_docking_generated/17_docking_results.csv":
        lambda rows: sum(1 for r in rows if r.get("vina_top") not in (None, "", "nan")),
}

def dig(obj, dotted_key):
    for part in dotted_key.split("."):
        obj = obj[part]
    return obj

def verify_counts():
    if not os.path.exists(COUNTS):
        print("00_counts.csv 없음:", COUNTS)
        return False
    mismatches = []
    checked = 0
    with io.open(COUNTS, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n = row["n"]
            source = row["source"]
            path, _, key = source.partition(":")
            full = os.path.join(ROOT, path.replace("/", os.sep))
            if not os.path.exists(full):
                mismatches.append((n, "원본 파일 없음", source))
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
                mismatches.append((n, got, source))
    return len(mismatches) == 0, checked, mismatches

ok, checked_n, mm = verify_counts()
print(f"검산 완료: {checked_n}개 항목")
print(f"불일치: {len(mm)}건")
for n, got, src in mm:
    print(f"  {n} / 원본={got}  ({src})")
print()
if not ok:
    print("불일치 있음 → 보고서를 생성하지 않는다.")
    if len(mm) >= 1:
        sys.exit(1)

# ---- 이후 섹션별 텍스트 카운트 유지하며 docx 생성 --------------------
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

FIGDIR = os.path.join(ROOT, "experiment", "06_figures")
ADMET_SUMMARY = os.path.join(ROOT, "experiment", "13_admet", "13_admet_summary.md")
# 최종 후보 표의 정본은 CSV 다. 요약 md 는 유효숫자가 깎여 있어 표에 쓰지 않는다 (12/15).
FINAL_CANDIDATES = os.path.join(ROOT, "experiment", "13_admet", "13_final_candidates.csv")

def fig_exists(name):
    # 호출부는 이미 ".png" 가 붙은 이름을 넘긴다. 덧붙이면 fig6_x.png.png 를 찾아
    # 전부 없는 것이 되고 figure() 가 그림 삽입 전에 return 한다 (12/13 수정).
    if not name.lower().endswith(".png"):
        name += ".png"
    return os.path.isfile(os.path.join(FIGDIR, name))

# 후보 표 — 정본 CSV 에서 읽는다 (12/15 수정)
#
# 전에는 13_admet_summary.md 를 파싱했다. 그 표는 유효숫자가 깎여 있어
# vina_top -11.00924 가 "-11", CNNaffinity 8.024953 이 "8" 로 들어갔고,
# 1등과 3등이 같은 값으로 보였다. W13 24쪽 "실제 결과 파일의 수만 쓴다"에 어긋난다.
# 더 나쁜 것은 정본 CSV 를 아예 읽지 않아 **CSV 가 없어도 보고서가 나왔다**는 점이다.
# 중단 조건이 말뿐이었다. 요약본으로 조용히 넘어가는 경로는 두지 않는다.

CAND_COLS = {
    "rank": "final_rank",
    "dock_id": "dock_id",
    "chembl_id": "chembl_id",
    "vina_top": "vina_top",
    "cnn_affinity_top": "cnn_affinity_top",
    "herg_pct": "hERG_drugbank_approved_percentile",
    "ames_pct": "AMES_drugbank_approved_percentile",
    "dili_pct": "DILI_drugbank_approved_percentile",
    "qed": "QED",
    "solubility": "Solubility_AqSolDB",
}
CAND_DIGITS = {"vina_top": 3, "cnn_affinity_top": 3, "herg_pct": 1, "ames_pct": 1,
               "dili_pct": 1, "qed": 3, "solubility": 2}
N_FINAL = 30


def _stop(msg):
    """중단 조건 — 추정으로 채우지 않고 멈춘다."""
    print("중단: " + msg)
    print("정본 파일을 복구한 뒤 다시 돌린다. 요약본이나 기억으로 채우지 않는다.")
    sys.exit(3)


def load_final_candidates():
    if not os.path.isfile(FINAL_CANDIDATES):
        _stop("최종 후보 정본이 없다 — experiment/13_admet/13_final_candidates.csv")
    with io.open(FINAL_CANDIDATES, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        _stop("13_final_candidates.csv 가 비어 있다")
    missing = [c for c in CAND_COLS.values() if c not in rows[0]]
    if missing:
        _stop("13_final_candidates.csv 에 열이 없다: " + ", ".join(missing))
    if len(rows) != N_FINAL:
        _stop("최종 후보가 %d행이다 (기대 %d행). 00_counts.csv 와 어긋난다"
              % (len(rows), N_FINAL))

    rows_out = []
    for r in sorted(rows, key=lambda x: int(x["final_rank"])):
        out = {"rank": int(r["final_rank"]),
               "dock_id": r["dock_id"],
               "chembl_id": r["chembl_id"]}
        for key, col in CAND_COLS.items():
            if key in ("rank", "dock_id", "chembl_id"):
                continue
            raw = r[col]
            if raw == "" or raw is None:
                _stop("%s 의 %s 값이 비어 있다" % (r["dock_id"], col))
            out[key] = "%.*f" % (CAND_DIGITS[key], float(raw))
        rows_out.append(out)
    return rows_out


CAND = load_final_candidates()

doc = Document()
style = doc.styles['Normal']
style.font.name = '맑은 고딕'
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.space_before = Pt(0)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
for lvl, sz in [(1,18),(2,14)]:
    st = doc.styles[f'Heading {lvl}']
    st.font.size = Pt(sz)
    st.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)

# 섹션별 카운터
SECTION_LIMITS = {
    "요약": (600, 1, 0),
    "질환·타겟 선정": (1400, 4, 0),
    "데이터": (800, 2, 0),
    "파이프라인 개요": (600, 2, 1),   # 표 2개: 단계별 역할 + 1단계 필터 기준 (12/15, W13 8·9쪽)
    "활성 예측 모델 비교": (1600, 3, 1),
    "도킹 설정과 검증": (1600, 4, 2),
    "스크리닝 결과": (1400, 3, 2),
    "최종 후보 구조": (1400, 3, 2),
    "탐색 범위": (1000, 3, 1),
    "한계와 재현성": (1900, 0, 0),
    "참고문헌": (250, 1, 0),
}
counts = {k: {"text":0,"tables":0,"figures":0} for k in SECTION_LIMITS}
_active_section = None

def set_section(name):
    global _active_section
    _active_section = name

def para(text=None, style=None):
    p = doc.add_paragraph(style=style)
    if text is not None:
        p.add_run(text)
        if _active_section:
            counts[_active_section]["text"] += len(text)
    return p

def heading(text, level=1):
    return doc.add_heading(text, level=level)

def bullet(text):
    p = doc.add_paragraph(text, style='List Bullet')
    if _active_section:
        counts[_active_section]["text"] += len(text)
    return p

def table_rows(rows, title=None):
    global _active_section
    if _active_section is None:
        _active_section = "요약"
    if title:
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(10)
    t = doc.add_table(rows=0, cols=len(rows[0]))
    t.style = 'Light Grid Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for row in rows:
        cells = t.add_row().cells
        for i, c in enumerate(row):
            cells[i].text = str(c)
    counts[_active_section]["tables"] += 1
    return t

def figure(path, cap):
    global _active_section
    if _active_section is None:
        _active_section = "요약"
    if not fig_exists(path):
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(FIGDIR, path), width=Inches(4.7))  # 6.0 -> 5.6 -> 5.2 -> 5.0: 쪽수가 늘 때 본문보다 그림 폭을 먼저 줄인다 (12/21)
    cap_p = doc.add_paragraph()
    r = cap_p.add_run(cap)
    r.italic = True
    r.font.size = Pt(9)
    counts[_active_section]["figures"] += 1

# ===== 섹션 집필 =====

set_section("요약")
heading("1. 요약", 1)
para(
    "이 보고서는 HR+/HER2− 전이성 유방암에서 CDK4/6 억제제 획득 내성의 기전인 "
    "cyclin E1–CDK2 활성화를 표적하는 계산 스크리닝 파이프라인을 다룬다. "
    "ChEMBL 37의 구조 보유 분자 2,897,819개(전체 2,921,148개 중)에서 "
    "물리화학 필터링과 ML 활성 예측을 거쳐 "
    "다양성 선별로 1,000개를 고르고, GNINA 도킹과 ADMET-AI 필터를 통과한 최종 후보 30개의 "
    "우선순위를 매겼다. 계산은 모두 예측값이며 실험 검증은 수행하지 않았다."
)
table_rows([
    ["단계", "들어감 → 나옴", "비고"],
    ["1단계 물리화학 필터", "2,897,819 → 1,423,957",
     "chembl_37_chemreps.txt.gz (구조 없는 23,329개 제외), 통과율 49.1%"],
    ["2단계 ML 활성 예측", "1,423,956 → 20,000", "Morgan+RF, 상위 20,000"],
    ["3단계 다양성 선별", "10,000 → 1,000", "sphere exclusion, 골격 775종"],
    ["4단계 GNINA 도킹", "996 → 995", "상위 100개 ADMET으로"],
    ["5단계 ADMET", "100 → 30", "하드 필터 통과 전부"],
], title="표 1. 스크리닝 깔때기")
para(
    "최종 후보 30개는 상위 30개를 고른 것이 아니라 ADMET 하드 필터를 통과한 전부다. "
    "6단계로 REINVENT prior sampling을 돌려 집합 밖에 새 분자 10,000개를 생성하고, "
    "그 중 신규 9,609개를 같은 필터·모델로 평가해 도킹 후보 50개를 추렸다."
)

set_section("질환·타겟 선정")
heading("2. 질환·타겟 선정", 1)
para(
    "질환은 '유방암'이 아니라 CDK4/6 억제제 획득 내성을 가진 HR+/HER2− 전이성 유방암으로 좁혔다. "
    "승인된 선택적 CDK2 억제제는 아직 없다. 다만 임상 1~2상 후보는 여럿이므로 "
    "미충족 수요가 전혀 해결되지 않은 영역은 아니다(01_data.md 표)."
)
table_rows([
    ["후보", "개발사", "단계"],
    ["tegtociclib (PF-07104091)", "Pfizer", "1/2a상 (NCT04553133)"],
    ["INCB123667", "Incyte", "1상 (NCT05238922)"],
    ["INX-315", "Inyclix Bio", "1/2상 (NCT05735080)"],
    ["BG-68501", "BeOne Medicines", "1a/1b상 (NCT06257264)"],
    ["BLU-222", "Blueprint", "1/2상 — 전략적 중단"],
], title="표 2. 임상 단계 선택적 CDK2 억제제 후보 (출처: JCI 리뷰 doi:10.1172/JCI207631)")
para(
    "근거 URL은 아래와 같다. 2건은 이 컴퓨터에서 자동 조회가 막혔을 뿐 URL이 틀린 것이 아니므로 "
    "상태를 그대로 남긴다(01_data.md 근거 URL 표)."
)
table_rows([
    ["근거 종류", "URL", "2026-11-23 확인"],
    ["타겟–질환 연관 (Open Targets)", "https://platform.opentargets.org/target/ENSG00000123374", "HTTP 200"],
    ["연관 근거 상세 (Open Targets)", "https://platform.opentargets.org/evidence/ENSG00000123374/MONDO_0007254", "HTTP 200"],
    ["단백질 기능·서열 (UniProt)", "https://rest.uniprot.org/uniprotkb/P24941.json", "HTTP 200"],
    ["단백질 구조 (RCSB PDB)", "https://www.rcsb.org/structure/3RPR", "HTTP 200"],
    ["활성 데이터 타겟 (ChEMBL)", "https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL301/", "HTTP 200"],
    ["질환 맥락 리뷰 (JCI)", "https://doi.org/10.1172/JCI207631", "자동 조회 503 — 브라우저로 확인"],
    ["임상시험 (tegtociclib)", "https://clinicaltrials.gov/study/NCT04553133", "자동 조회 실패(TLS) — 브라우저로 확인"],
], title="표 3. 근거 URL (원자료: experiment/00_target_evidence/)")
para(
    "후보 타겟 비교는 아래 표와 같다. CDK2의 Open Targets 연관 점수 0.1426은 "
    "CDK4/6(0.73~0.74)의 5분의 1 수준이다."
)
table_rows([
    ["타겟", "역할", "Open Targets 연관 점수", "채택 여부"],
    ["CDK6", "세포주기 G1 키나아제", "0.7441", "제외 — 승인 약물 있음, 전제가 그 약물의 내성"],
    ["CDK4", "세포주기 G1 키나아제", "0.7325", "제외 — 같은 이유"],
    ["CCNE1", "cyclin E1, CDK2 조절 소단위", "0.5125", "제외 — ATP 포켓 없어 도킹 대상 아님"],
    ["CDK2", "cyclin E1–CDK2 촉매 소단위", "0.1426", "채택"],
    ["CDK1", "세포주기 M기 키나아제", "0.1421", "제외 — 정상 세포 분열에 필수, 선택성 어려움"],
], title="표 4. 후보 타겟 비교 (출처: Open Targets, experiment/00_target_evidence/)")
para(
    "낮은 점수는 '틀린 표적'이 아니라 승인 약물이 없고 증거가 최근에 쌓이는 단계로 읽는다. "
    "선정의 직접 근거는 JCI 리뷰이고 Open Targets는 교차 확인용이다(01_data.md §후보 타겟 비교). "
    "한계: Open Targets 점수는 하위유형별 내성 맥락을 반영하지 않는다."
)
para(
    "사용한 구조는 PDB 3RPR(1.75 Å, chain A 단독, 리간드 25Z)이다. "
    "3RPR은 변이 없는 wild type 사람 CDK2다(01_data.md 단백질 구조 선정; "
    "experiment/00_target_evidence/3RPR_wildtype_evidence.txt). "
    "UniProt P24941의 1–298 전체와 대응하고 SEQADV 8개는 전부 EXPRESSION TAG이며 "
    "ENGINEERED MUTATION 항목은 0개이며, 파일 전체에 변이(mutation) 문자열이 "
    "한 번도 없다. "
    "탈락시킨 구조는 6INL(결손 구간 148–162가 포켓 잔기 Asp145 직후, 결합 부위 신뢰도 저하)과 "
    "5L2W(해상도 2.80 Å, cyclin E 동반으로 불필요하게 복잡)다. "
    "한계: 이 구조로 변이 특이적 작용은 판정할 수 없다."
)
table_rows([
    ["레코드", "내용", "뜻"],
    ["DBREF", "UNP P24941 CDK2_HUMAN 1–298", "UniProt P24941 1–298 전체와 대응"],
    ["SOURCE", "HOMO SAPIENS, taxid 9606, GENE: CDK2", "사람 CDK2"],
    ["SEQADV", "8개 전부 EXPRESSION TAG (−7~0)", "ENGINEERED MUTATION 0개"],
    ["파일 전체", "mutation 문자열 0회", "점 변이 미기재"],
], title="표 5. 3RPR wild type 근거 (01_data.md 단백질 구조 선정)")

set_section("데이터")
heading("3. 데이터", 1)
para(
    "ChEMBL에서 CDK2(CHEMBL301)의 IC50/Ki/Kd 5,367건을 수집해 정제했다. "
    "부등호 데이터 1,727건(32%)은 정확한 수치가 아니어서 회귀 학습에서 제외했고, "
    "동일 분자는 pActivity 로그 공간 중앙값으로 통합했다(01_data.md). "
    "분류 라벨은 pActivity 6.0(IC50 1 μM)을 경계로 나눴다. 6.0 이상이 활성(label=1), "
    "미만이 비활성(label=0)이다(scripts/04_scaffold_split.py ACTIVITY_CUTOFF)."
)
table_rows([
    ["정제 단계", "제거", "잔여"],
    ["SMILES 누락", "6", "5,361"],
    ["활성값 누락", "58", "5,303"],
    ["nM 외 단위", "52", "5,251"],
    ["부등호 데이터", "1,727", "3,524"],
    ["분자 단위 중앙값 통합", "—", "2,724개 분자"],
], title="표 6. 활성 데이터 정제 (출처: experiment/01_chembl_cdk2_activity.csv)")
para(
    "학습용 분할은 scaffold split으로 했다. Murcko scaffold 1,173종 기준 80/10/10 분할이고 "
    "split 간 골격 교집합은 전부 0이다. test의 모든 분자는 처음 보는 골격이다(01_data.md)."
)
table_rows([
    ["split", "분자 수", "비율", "활성", "활성 비율", "scaffold 수", "pActivity 중앙값"],
    ["train", "2,176", "80.0%", "1,483", "68.2%", "628", "6.56"],
    ["val", "272", "10.0%", "143", "52.6%", "272", "6.02"],
    ["test", "273", "10.0%", "159", "58.2%", "273", "6.13"],
], title="표 7. Scaffold split (experiment/04_split/)")

set_section("파이프라인 개요")
heading("4. 파이프라인 개요", 1)
para(
    "전체 파이프라인은 싼 계산으로 많이 걸러내고 비싼 계산을 적은 수에만 쓰는 깔때기다. "
    "단계마다 쓰는 정보의 성격이 다르다(03_screening.md)."
)
figure("fig6_pipeline_funnel.png",
       "그림 1. 단계별 통과 분자 수 (원본: experiment/06_figures/fig6_pipeline_funnel.png)")
table_rows([
    ["단계", "들어감 → 나옴", "환경", "도구", "스크립트"],
    ["1. 물리화학 필터", "2,897,819 → 1,423,957", "학교 리눅스 CPU", "RDKit", "07_physchem_filter.py"],
    ["2. ML 활성 예측", "1,423,956 → 20,000", "로컬 CPU 8스레드", "Morgan+RF", "08_ml_screen.py"],
    ["3. 다양성 선별", "10,000 → 1,000", "로컬 CPU", "sphere exclusion", "09_diversity_select.py"],
    ["4. GNINA 도킹", "996 → 995 → 상위 100", "Colab T4", "GNINA", "11_dock_1000.ipynb"],
    ["5. ADMET", "100 → 30", "로컬 CPU", "ADMET-AI 2.0.1", "13_admet.py"],
], title="표 8. 단계별 역할과 도구 (03_screening.md)")
para(
    "1단계 물리화학 필터의 기준과 탈락 수는 아래와 같다. 순서대로 적용했고 집계는 "
    "처음 걸린 사유 기준이다. 가장 많이 걸러낸 것은 lead-like 조건(104만 개, 36%)이다. "
    "도킹 시간이 회전결합 수에 비례하므로 출발 물질을 lead-like 영역에 두었다. "
    "다만 Ro5와 lead-like는 경구 흡수 경험칙이고 결합력·효능의 근거가 아니다. "
    "실제로 이 조건은 알려진 CDK2 활성 분자의 45%도 떨어뜨린다(03_screening.md §1단계). "
)
table_rows([
    ["탈락 사유", "제거 수", "기준"],
    ["파싱 실패·무기 원소", "619", "구조를 못 읽거나 금속 착물"],
    ["크기 범위 밖", "142,094", "중원자 < 10 또는 > 50"],
    ["lead-like 위반", "1,039,701", "MW > 450 또는 회전결합 > 7"],
    ["Lipinski(Ro5) 위반", "149,073", "logP > 5, HBD > 5, HBA > 10"],
    ["PAINS 구조", "87,750", "위양성 빈발 구조"],
    ["중복 구조", "54,625", "정규 SMILES 동일"],
], title="표 9. 1단계 물리화학 필터 (experiment/07_filter/07_filter_counts.json)")
para(
    "단계 사이에서 수가 줄어든 자리는 세 곳이다. 2단계 입력이 1개 적은 것은 표준화에서 "
    "1개가 빠졌기 때문이고, 3단계 입력 10,000개는 2단계가 저장한 상위 20,000개 중 "
    "점수 상위 10,000개다. 도킹 입력 996개는 3단계 1,000개 중 3D 구조 생성 성공 수다"
    "(실패 4개: MMFF 힘 상수 없음 3, embed 실패 1)(03_screening.md §단계별 수). "
)

set_section("활성 예측 모델 비교")
heading("5. 활성 예측 모델 비교", 1)
para(
    "분자를 수치로 표현하는 방식이 다른 세 계열을 같은 scaffold split, 같은 평가 함수로 비교했다. "
    "지문(Morgan+RF), 트랜스포머(ChemBERTa 2종), 그래프(Chemprop D-MPNN)다. "
    "앞의 두 계열은 고정된 표현을 분류기 2종(RF·LogReg)에 넣었고, "
    "D-MPNN은 표현 학습과 분류를 한 네트워크에서 함께 한다 "
    "(03_screening.md §2단계)."
)
figure("fig2_model_comparison.png",
       "그림 2. 3계열 대표 모델 4종의 PR 곡선과 7개 조합의 지표·EF 천장 (원본: experiment/06_figures/fig2_model_comparison.png)")
table_rows([
    ["모델", "계열", "PR-AUC", "ROC-AUC", "precision", "recall"],
    ["Morgan + RF", "지문", "0.8807", "0.8231", "0.7403", "0.8428"],
    ["ChemBERTa-10M-MTR + RF", "트랜스포머", "0.8637", "0.7985", "0.7000", "0.8365"],
    ["Chemprop D-MPNN", "그래프", "0.8577", "0.8107", "0.7288", "0.8113"],
    ["ChemBERTa-10M-MTR + LogReg", "트랜스포머", "0.8355", "0.7875", "0.7643", "0.7547"],
    ["ChemBERTa-77M-MLM + RF", "트랜스포머", "0.8262", "0.7446", "0.6309", "0.9245"],
    ["Morgan + LogReg", "지문", "0.7611", "0.7345", "0.7405", "0.7358"],
    ["ChemBERTa-77M-MLM + LogReg", "트랜스포머", "0.7400", "0.6832", "0.6962", "0.6918"],
], title="표 10. 모델 비교 결과 (scaffold split test 273개, 활성 159개; 03_screening.md)")
para(
    "채택은 Morgan+RF(PR-AUC 0.881)다. 표현을 학습하는 두 계열이 모두 고정된 지문에 졌다. "
    "학습 데이터가 2,721개로 작고 화학적으로 몇 개 골격에 몰려 있어, "
    "부분 구조를 직접 세는 표현과 트리 모델이 유리하다. "
    "Chemprop D-MPNN은 사전학습 없이 2,176개로 표현을 배웠는데도 ROC-AUC 0.8107로 2위다 "
    "(03_screening.md)."
)
para(
    "두 ChemBERTa는 구조와 파라미터가 완전히 같다(hidden 384, layer 3, head 12, 3.43M). "
    "다른 것은 사전학습 데이터 규모(1,000만 vs 7,700만)와 목표뿐이다. "
    "데이터가 적은 10M-MTR이 이겼으므로 규모만으로는 설명되지 않는다. 다만 두 조건이 "
    "함께 다르므로 이 비교만으로 목표의 차이를 원인으로 단정할 수는 없다 "
    "(03_screening.md §10M-MTR vs 77M-MLM)."
)
para(
    "지표로 EF를 쓰려 했으나 test 활성 비율이 58.2%라 EF의 이론적 최대값이 "
    "1/0.582 = 1.717이다. 상위를 전부 맞혀도 넘을 수 없고 RF 2종이 그 천장에 닿았다. "
    "지표가 모델을 구분하지 못하므로 비교는 PR-AUC·ROC-AUC로 했다. "
    "이 조건은 2단계 적용 시 라이브러리를 배경으로 바꿔 되살렸다(후술)."
)
para(
    "사전학습 가중치 출처와 무결성은 아래와 같다. ChemBERTa는 HuggingFace revision을 "
    "고정하지 않았다. 대신 실제로 쓴 가중치 파일의 sha256을 적어 같은 가중치인지 확인하게 했다 "
    "(03_screening.md §사전학습 가중치 출처와 무결성). "
)
table_rows([
    ["모델", "config architectures", "hidden/layer/head", "pytorch_model.bin sha256"],
    ["ChemBERTa-10M-MTR", "RobertaForRegression", "384 / 3 / 12", "f4363d33047eef060388f6b2b1a95ac057bc58c396404c503c2b4fa3eda44d83"],
    ["ChemBERTa-77M-MLM", "RobertaForMaskedLM", "384 / 3 / 12", "95571af26b61ba8d56b9d61ff108b5c9afe96fd69ea3cbd1901d9421e3d2dd6d"],
], title="표 11. ChemBERTa 가중치 sha256 (03_screening.md)")

set_section("도킹 설정과 검증")
heading("6. 도킹 설정과 검증", 1)
para(
    "도킹 도구는 GNINA v1.3.3이다. Vina 계열 탐색으로 pose를 만든 뒤 3D CNN으로 다시 채점한다. "
    "Conv3d 입력 텐서는 Def2018 기준 (N, 28, 48, 48, 48)이다 "
    "(02_docking.md §1 도킹 도구)."
)
figure("fig7_docking_time.png",
       "그림 3. 리간드 20개 도킹 시간 실측 (원본: experiment/06_figures/fig7_docking_time.png)")
para(
    "CNN 채점의 추가 비용이 사실상 0임을 실측으로 확인했다. "
    "CNN 켬 63.5초 vs 끔 62.5초(중앙값, 짝지은 4쌍). "
    "병목은 CNN이 아니라 CPU의 도킹 탐색(Monte Carlo)이며, 무료 Colab은 vCPU 2코어라 "
    "여기서 제한된다. CNNscore라는 독립 지표를 하나 더 얻으므로 CNN을 켠 채로 둔다 "
    "(02_docking.md §3 결론 1)."
)
table_rows([
    ["리간드", "회전결합", "A. CNN 켬", "B. CNN 끔"],
    ["CHEMBL57325", "2", "68.0초", "66.9초"],
    ["CHEMBL81196", "5", "61.1초", "58.0초"],
    ["CHEMBL79364", "5", "65.8초", "73.1초"],
    ["CHEMBL100979", "1", "19.4초", "23.5초"],
    ["중앙값", "—", "63.5초", "62.5초"],
    ["평균", "—", "53.6초", "55.4초"],
], title="표 12. 도킹 속도 실측 (원자료: experiment/02_gnina_speed/02_gnina_timing.csv; 02_docking.md)")
para(
    "도킹 시간은 분자 크기에 비례한다. 회전결합 수 Spearman ρ 0.875, 중원자 수 0.945다 "
    "(02_docking.md). 가장 작은 분자(중원자 17, 회전결합 1)가 19.4초, "
    "가장 큰 분자(중원자 31, 회전결합 9)가 137.7초로 7배 차이다. "
    "lead-like 조건(회전결합 ≤7, MW ≤450)은 이 꼬리를 잘라 평균 도킹 시간을 낮춘다."
)
para(
    "이 실측으로 도킹 대상을 3,000개에서 1,000개로 줄였다. "
    "60초/개면 3,000개는 약 50시간으로 무료 Colab에서 현실적이지 않다. "
    "1,000개면 나흘 분할 처리가 가능하다. 줄어든 만큼은 앞단 ML 통과 기준을 높여 보완했다 "
    "(02_docking.md §3 결론 2; 00_log.md 2026-11-04 결정 2). "
)
para(
    "실측은 996개에 21.7시간(78,142초), 분자당 중앙값 77.8초다. "
    "회귀로 추정한 19~22시간 안에 들었다(02_docking.md §6-1). "
)
para(
    "작업자를 2개로 늘려도 빨라지지 않았다. 같은 12개를 다시 돌리니 직렬 1,003.3초 대 "
    "병렬 1,016.6초로 0.99배다. 점수 차이는 0.000000이고 포즈 SDF 12쌍이 바이트 단위로 "
    "같았다(검증 15항목 실패 0건). GPU 메모리는 최대 205 MiB, T4의 1.3%다. 병목이 GPU가 "
    "아니라 vCPU 2코어 탐색이라는 결론을 방법이 다른 실험이 다시 가리켰다(02_docking.md §6-2). "
)
para("도킹 검증(redocking)은 기준 2.0 Å 를 통과했다(02_docking.md §4).")
table_rows([
    ["검증", "입력", "top-pose RMSD", "9개 pose 중 최소", "판정"],
    ["A", "결정 좌표를 그대로 입력", "0.60 Å", "0.60 Å", "합격"],
    ["B", "SMILES에서 3D 구조를 새로 생성해 입력", "0.56 Å", "0.56 Å", "합격"],
], title="표 13. Redocking 검증 (기준 2.0 Å; 02_docking.md)")
para(
    "RMSD는 rdMolAlign.CalcRMS로 계산했다(대칭만 고려, 정렬하지 않음). "
)
para(
    "양수 도킹 점수(+1.10 kcal/mol)의 원인을 추정했으나 실측으로 기각했다. "
    "CHEMBL271182를 16/20/24 Å 박스로 재도킹하니 −8.80/−8.93/−8.91로 "
    "차이가 0.13 kcal/mol뿐이었다. 박스 크기가 원인이 아니었다. "
    "실제 원인은 리간드 3D 구조 생성이었다(02_docking.md §5)."
)
table_rows([
    ["박스", "Vina", "CNNscore"],
    ["16 Å (현행)", "−8.80", "0.846"],
    ["20 Å", "−8.93", "0.787"],
    ["24 Å", "−8.91", "0.867"],
], title="표 14. 박스 크기 점검 (02_docking.md §5)")
para(
    "고친 리간드 준비 코드(시드 고정, MMFF 2000회, 수렴 확인)로 재실행하니 "
    "CHEMBL271182가 +1.10 → −8.56이 됐고 20개 중 양수 점수가 0개가 됐다. "
)
para(
    "확정 설정은 아래와 같다(02_docking.md §6). "
    "CNN을 켜면 gnina가 pose를 CNNscore 순으로 정렬하므로 pose 1의 Vina 점수가 "
    "Vina 기준 최선값이 아니다. 그래서 vina_top(pose 1)과 vina_best(전체 최소)를 모두 기록한다."
)
table_rows([
    ["항목", "값"],
    ["대상 분자 수", "1,000개 (ML + 다양성 선별 통과분)"],
    ["박스", "center (92.37, 80.29, −47.95), size 16.1×15.8×16.5 Å"],
    ["exhaustiveness", "8"],
    ["num_modes", "9"],
    ["seed", "1"],
    ["CNN", "rescore 켬"],
    ["예상 소요", "약 15시간 (하루 4시간 × 4일)"],
    ["리간드 준비", "ETKDG 시드 고정(42), MMFF 2000회, 수렴 확인"],
], title="표 15. 본 도킹 확정 설정 (02_docking.md §6)")
figure("fig8_docking_scores.png",
       "그림 4. 도킹 점수 분포와 2단계 ML 점수 vs 4단계 Vina Spearman 상관 (원본: experiment/06_figures/fig8_docking_scores.png)")

set_section("스크리닝 결과")
heading("7. 스크리닝 결과", 1)
para(
    "2단계 ML 점수를 142만 개 전체에 적용했다(로컬 CPU 8스레드, 60분, 초당 약 390개). "
    "상위 20,000개(경계 점수 0.635)를 다음 단계로 넘겼고, "
    "그 안에 있던 알려진 CDK2 분자 911개는 후보에서 제외했다. "
    "라이브러리가 ChEMBL 전체이므로 학습 분자가 그 안에 들어 있고, "
    "이들은 신규 후보가 아니다(순위는 08_known_ranks.csv에 남겼다) "
    "(03_screening.md §2단계 적용). "
)
figure("fig4_ml_screen.png",
       "그림 5. 142만 개 ML 점수 분포와 test 분자 회수 곡선 (원본: experiment/06_figures/fig4_ml_screen.png)")
table_rows([
    ["예측 확률", "분자 수", "비율"],
    ["≥ 0.5", "154,536", "10.85%"],
    ["≥ 0.7", "9,076", "0.64%"],
    ["≥ 0.9", "920", "0.065%"],
], title="표 16. 142만 개 ML 점수 분포 (03_screening.md)")
para(
    "학습 데이터는 train+val 2,448개만 썼다. test 273개는 끝까지 제외해 "
    "142만 개 라이브러리 안에서 '학습에 쓰지 않은 미지의 분자' 역할을 하게 했다. "
    "그래서 상위 1% 기준 EF 38.2가 나왔다. 5장에서 천장 1.717 때문에 포기했던 지표를 "
    "조건을 바꿔 되살린 것이다(03_screening.md §EF 천장 문제를 푼 방법)."
)
table_rows([
    ["기준", "라이브러리 안 test 활성 68개 중", "EF"],
    ["상위 0.1% (1,424개)", "8개", "117.6"],
    ["상위 1% (14,240개)", "26개", "38.2"],
    ["상위 5% (71,198개)", "39개", "11.5"],
], title="표 17. 라이브러리 배경 농축 측정 (03_screening.md)")
para(
    "test 활성 분자의 순위 중앙값은 상위 2.07%, 비활성 분자의 순위 중앙값은 상위 40.12%다. "
    "scaffold split이므로 이 68개의 골격은 학습에 전혀 쓰이지 않았다. "
    "즉 처음 보는 골격의 활성 분자를 142만 개 중에서 상위로 끌어올렸다는 뜻이다 "
    "(03_screening.md)."
)
para(
    "3단계 다양성 선별은 점수 상위 10,000개에서 sphere exclusion(Tanimoto 0.6)으로 "
    "1,000개를 골랐다. 기준을 완화하지 않고 1,000개를 채웠고 유사체로 제외된 분자는 2,556개다. "
    "Butina가 아니라 점수 순서 sphere exclusion을 쓴 이유는 "
    "클러스터 중심이 점수와 무관하게 정해져 유망한 분자를 놓칠 수 있기 때문이다 "
    "(03_screening.md §3단계)."
)
figure("fig5_diversity.png",
       "그림 6. 선별 방식별 구조 중복과 도킹 대상의 물성 분포 (원본: experiment/06_figures/fig5_diversity.png)")
table_rows([
    ["항목", "다양성 선별 1,000개", "점수 상위 1,000개 (비교용)"],
    ["서로 다른 Murcko 골격 수", "775", "426"],
    ["집합 내 최근접 유사도 평균", "0.526", "0.788"],
], title="표 18. 다양성 선별 결과 (experiment/09_diversity/; 03_screening.md)")
para(
    "점수만 보고 1,000개를 뽑으면 골격이 426종이지만 sphere exclusion으로는 775종이 됐다. "
    "같은 도킹 시간(실측 21.7시간)으로 1.8배 넓은 화학 공간을 보기 위한 선택이다. "
    "선택된 분자의 RF 점수는 0.760~1.000이고 ML 순위로는 4,363위까지 내려갔다. "
    "점수를 일부 포기하고 구조적 다양성을 얻은 것이다(03_screening.md)."
)

set_section("최종 후보 구조")
heading("8. 최종 후보 구조", 1)
para(
    "4단계 도킹 995개 중 Vina·CNNaffinity 순위 평균으로 상위 100개를 뽑아 "
    "ADMET-AI로 예측했다(04_admet.md). "
    "도킹 점수 중앙값은 −8.657, 최저 −11.155, CNNaffinity 중앙값 7.149다 "
    "(02_docking.md §6-1)."
)
para(
    "두 점수(Vina vs CNNaffinity)의 Spearman ρ는 도킹 995개에서 −0.431이다. 크기가 작아 서로 다른 "
    "순위를 준다. 상위 100개를 순위 평균으로 고른 설계는 그래서 타당하다(02_docking.md)."
)
para(
    "CNN rescore가 충돌 포즈를 1위로 올린 경우가 있다: vina_top이 양수인 분자 9개(0.9%)의 "
    "vina_best는 전부 음수(−7.6~−9.9)다. 두 값을 모두 기록한 덕분에 보였다"
    "(02_docking.md §6-1 결론 4)."
)
figure("fig9_admet_funnel.png",
       "그림 7. ADMET 항목별 탈락 수와 문턱값 민감도 (원본: experiment/06_figures/fig9_admet_funnel.png)")
table_rows([
    ["항목", "값"],
    ["입력", "100 (4단계 도킹 상위 100개)"],
    ["hERG 탈락", "15"],
    ["AMES 탈락", "5"],
    ["DILI 탈락", "58"],
    ["하드 필터 통과 (중복 위반 1회 집계)", "30"],
    ["최종 후보", "30"],
], title="표 19. ADMET 하드 필터 결과 (experiment/13_admet/13_admet_stats.json)")
para(
    "스크립트에 상한 30(N_FINAL)이 있지만 통과 수가 30이어서 잘리지 않았다. "
    "상위 30개를 고른 것이 아니다(04_admet.md §6 ⚠)."
)
para(
    "문턱값 민감도는 기대와 반대로 나왔다. 문턱을 80에서 95로 옮기면 통과가 28배 늘어난다. "
    "견고하다는 증거가 아니라 민감하다는 증거다(04_admet.md §6 ⚠). "
)
table_rows([
    ["탈락 문턱값", "통과 분자 수"],
    ["백분위 > 80 이면 탈락", "2"],
    ["백분위 > 90 이면 탈락 (채택)", "30"],
    ["백분위 > 95 이면 탈락", "56"],
], title="표 20. 탈락 문턱값에 따른 통과 분자 수 (experiment/13_admet/13_admet_stats.json)")
para(
    "도킹 순위를 그대로 썼고 ADMET 지표에 가중치를 주어 섞지 않았다. "
    "가중치를 정할 근거가 없고 결과를 본 뒤에 고르면 원하는 분자가 올라오도록 맞춘 셈이 된다 "
    "(04_admet.md §3-3). "
)
para(
    "개별 항목 탈락 수를 더하면 78이지만 실제 탈락 분자는 70개다. 6개 분자가 2~3개 "
    "항목을 동시에 위반해 중복으로 세어졌다(2개 위반 4개, 3개 위반 2개). "
    "실질적으로 DILI 단일 지표가 깔때기를 지배했다(탈락 70개 중 58개). "
    "원인은 추정만 가능해 확인하지 않았으므로 원인으로 단정하지 않는다(04_admet.md §6 ⚠)."
)
figure("fig12_scaffold_highlight.png",
       "그림 8. 최종 후보 상위 8개의 2D 구조와 Bemis-Murcko scaffold 강조 "
       "(원본: experiment/06_figures/fig12_scaffold_highlight.png)")
para(
    "후보 30개에서 서로 다른 scaffold가 29개이고 둘이 공유하는 것은 1개뿐이다. "
    "3단계 다양성 선별이 의도대로 작동했다. "
    "다만 scaffold가 분자의 67~88%를 차지한다. 곁사슬이 적은 고리 중심 분자들이다. "
    "scaffold가 같다고 활성이 같은 것은 아니다(scripts/19_figures_scaffold.py)."
)

cand_rows = [["순위", "dock_id", "ChEMBL ID", "vina_top", "CNNaffinity", "hERG 백분위", "AMES 백분위", "DILI 백분위", "QED"]]
for c in CAND:
    cand_rows.append([
        c["rank"], c["dock_id"], c["chembl_id"], c["vina_top"], c["cnn_affinity_top"],
        c["herg_pct"], c["ames_pct"], c["dili_pct"], c["qed"],
    ])
table_rows(cand_rows, title="표 21. 최종 후보 30개 (원본: experiment/13_admet/13_final_candidates.csv)")
para(
    "수용성 예측(AqSolDB logS)은 중앙값 −4.15, 범위 −6.02~−2.98이다. "
    "위 값은 전부 계산 예측값이고 실험으로 측정한 약물동태·독성 자료가 아니다 "
    "(13_final_candidates.csv ⚠)."
)
para(
    "포켓 자세 재현은 redocking으로 확인했다. 3RPR 공결정 리간드 25Z의 결합 자세를 "
    "RMSD 0.56~0.60 Å로 재현했다. 기존 억제제와의 직접 비교는 하지 않았다 — "
    "5L2W의 dinaciclib과 비교하려면 두 구조를 같은 기준으로 다시 도킹해야 한다 "
    "(01_data.md; 02_docking.md)."
)

set_section("탐색 범위")
heading("9. 탐색 범위", 1)
para(
    "탐색 범위를 넓힌 방법은 두 가지다: 집합 안에서의 다양성 선별, "
    "집합 밖에서의 REINVENT 생성(03_screening.md; 06_reinvent.md)."
)
para(
    "첫째, 3단계 sphere exclusion으로 기존 집합 안에서 범위를 넓혔다. "
    "점수 상위 1,000개만 뽑으면 골격이 426종이지만 sphere exclusion으로 775종이 됐다 "
    "(03_screening.md §3단계). "
    "둘째, 6단계로 REINVENT prior sampling을 돌려 집합 밖에 분자를 만들었다. "
    "REINVENT는 SMILES를 token 열로 보고 다음 token을 예측하는 LSTM이라 "
    "학습 분포에서 새 SMILES를 만들어 낸다. "
    "활성 예측 비교는 지문·트랜스포머·그래프 3계열이고(5장), REINVENT는 거기 "
    "들어가지 않는 LSTM 기반 생성 모델이다. 쓰인 표현 계열은 모두 넷이 된다 "
    "(06_reinvent.md §1)."
)
table_rows([
    ["항목", "값"],
    ["생성 개수", "10,000"],
    ["temperature", "1.0"],
    ["seed", "20261117"],
    ["RDKit 유효", "9,852 (98.52%, 기준 ≥85% 통과)"],
    ["생성 내부 고유", "9,851 (99.99%)"],
    ["신규 (정확 일치 없음)", "9,609 (97.54%)"],
    ["1단계 필터 통과", "5,581 (58.1%, ChEMBL 51.0%)"],
    ["2단계 ML 상위 50", "50 (도킹 후보)"],
], title="표 22. REINVENT 생성 결과 (06_reinvent.md §5)")
figure("fig11_reinvent_space.png",
       "그림 9. REINVENT 생성 화학공간 t-SNE·ML 점수 분포·최근접 Tanimoto (원본: experiment/06_figures/fig11_reinvent_space.png)")
para(
    "생성 분자의 ML 점수 중앙값 0.342는 3단계 선별 1,000개(0.806)보다 낮다. "
    "prior는 CDK2를 모르므로 표적 특이성이 없다. "
    "이것은 결과를 보기 전에 적어 둔 한계이고(06_reinvent.md §4 한계 1), "
    "예상대로이며 숨길 결과가 아니다. "
    "따라서 이것은 실패가 아니라 깔때기를 ChEMBL에서 시작한 선택의 근거다(06_reinvent.md §5)."
)
para(
    "판정 기준은 결과를 보기 전에 정했다. 생성 10,000개, 유효율 하한 85%, "
    "중복은 canonical SMILES 정확 일치로만 제거, 필터와 ML은 1·2단계 코드를 "
    "기준 변경 없이 그대로 사용, 도킹 후보 50개(996개가 19~22시간이므로 50개는 약 1시간). "
    "142만 라이브러리와 242개(2.46%)가 정확히 일치했고 정확 일치는 제거했지만 "
    "유사 구조까지 걸러지지는 않는다(06_reinvent.md §5). 도킹에 넣은 50개 중 48개에서 "
    "점수가 나왔다. G010과 G037은 4단계와 같은 설정에서 실패했다."
)
table_rows([
    ["vina_top (낮을수록 선호)", "ChEMBL 995", "생성 48"],
    ["최저(최고점)", "−11.15", "−10.92"],
    ["중앙값", "−8.66", "−8.20"],
], title="표 23. ChEMBL 995 vs 생성 48 도킹 비교 (experiment/17_docking_generated/18_comparison.json; 06_reinvent.md)")

set_section("한계와 재현성")
heading("10. 한계와 재현성", 1)
para(
    "이 프로젝트는 계산 예측이다. 실험 검증을 하지 않았다. "
    "도킹 점수는 실험으로 검증된 결합 친화도가 아니고 순위를 정하는 도구다."
)
bullet("사전학습 데이터에 평가 분자가 포함됐는지 확인할 수 없다(ChemBERTa·REINVENT prior·ADMET-AI 모두). ChemBERTa는 HuggingFace revision을 고정하지 않았고 실제 쓴 가중치 파일의 sha256만 적었다(10M-MTR f4363d33…, 77M-MLM 95571af2…). REINVENT prior는 Zenodo DOI + sha256을 모두 적어 동일 수준의 출처 기록이 가능하다.")
bullet("1,528과 1,513은 서로 다른 것을 잰 값이다(1,528은 기준 통과 수, 1,513은 중복 제거 후 라이브러리 잔존 수). 차이 내역: 2,724 → scaffold split 대상 2,721(동일 구조 3개 병합) → 기준 통과 1,525 → 점수 라이브러리 존재 1,513(12개가 같은 구조로 다른 ChEMBL ID에 대표돼 중복 제거). 미설명 0개.")
bullet("ADMET 하드 필터는 문턱값에 민감하고 DILI 한 지표가 결과를 지배한다. 수치와 경위는 8장에 있다. 최종 후보 30개라는 수는 문턱값 선택에 따라 달라지는 값이므로 개수 자체에 의미를 두지 않는다.")
bullet("3RPR은 wild type이므로 CDK2 변이체에 대한 선택성이나 내성 기전 질문은 그 변이 구조를 따로 구해야 답할 수 있다.")
bullet("최종 후보 30개는 계산 예측 기준 우선순위이며 실험적 hit이 아니다.")
bullet("재현성 장치:")
bullet("난수 시드: ETKDGv3 randomSeed=42, RF random_state=42, GNINA seed 1, REINVENT sampling seed 20261117.")
bullet("Scaffold split·누출 방지: 같은 골격이 두 split에 걸치지 않는다(교집합 전부 0). val·test는 전부 단일 분자 골격이므로 test의 모든 분자는 처음 보는 골격이다. Scaler는 train에서만 fit했다.")
bullet("보고서 생성 경로: 본문의 근거와 수치는 skill/00_log.md~06_reinvent.md에 있고, 문체·분량 규칙은 skill/05_report_prompt.md에 있다. OpenCode에서 Solar Pro 4가 skill/screening-report/SKILL.md를 수행해 보고서를 만든다(opencode.json의 skills.paths). 문체가 어색하면 원고를 고치지 않고 05_report_prompt.md를 고쳐 다시 생성한다. 생성은 scripts/generate_final_report.py가 하며, 검산이 어긋나거나 섹션이 분량 상한을 넘기면 저장하지 않고 종료한다.")
bullet("스크립트·결과 파일 경로 명시: scripts/01_fetch_chembl_cdk2.py, scripts/08_ml_screen.py, scripts/13_admet.py, experiment/00_counts.csv, experiment/11_docking/11_docking_results.csv, experiment/13_admet/13_final_candidates.csv. 도킹 입력 SDF를 저장소에 커밋해 고정했다.")
bullet("검증 우선: 생성 분자 도킹 비교 전 조건 검증을 먼저 했다(scripts/18_compare_generated_docking.py — num_modes 두 집합 모두 9, dock_id 충돌 0건, G001~G050 전부 존재, 어긋나면 종료 코드 1로 중단). Spearman 직접 구현 교차 검증: scipy 없이 직접 구현한 Vina vs CNNaffinity ρ가 Colab 노트북이 독립적으로 계산한 값과 일치했다. 이 교차 검증에 쓴 값은 생성 분자 48개 기준 −0.386이고, 8장의 −0.431은 4단계 도킹 995개 기준이다. 서로 다른 집합이다.")

set_section("참고문헌")
heading("11. 참고문헌", 1)
para(
    "실제로 쓴 도구·데이터베이스의 원 논문만 싣는다(01_data.md §도구·DB 원 논문)."
)
table_rows([
    ["#", "문헌", "쓰인 곳"],
    ["1", "Seriak D, Kim JY, Shapiro GI, Giordano A. Next-generation CDK inhibitors in HR+/HER2− breast cancer. J Clin Invest. 2026;136(20):e207631. doi:10.1172/JCI207631", "2장 질환·타겟"],
    ["2", "Zdrazil B, et al. The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180–D1192. doi:10.1093/nar/gkad1004", "3장 데이터, 1단계"],
    ["3", "Schonbrunn E, et al. Development of highly potent and selective diaminothiazole inhibitors of cyclin-dependent kinases. J Med Chem. 2013;56:3768–3782. doi:10.1021/jm301234k", "2장 3RPR 구조"],
    ["4", "Ahmad W, Simon E, Chithrananda S, Grand G, Ramsundar B. ChemBERTa-2: Towards Chemical Foundation Models. arXiv:2209.01712. doi:10.48550/arXiv.2209.01712", "5장 트랜스포머"],
    ["5", "Heid E, et al. Chemprop: A Machine Learning Package for Chemical Property Prediction. J Chem Inf Model. 2024;64(1):9–17. doi:10.1021/acs.jcim.3c01250", "5장 D-MPNN"],
    ["6", "McNutt AT, Li Y, Meli R, Aggarwal R, Koes DR. GNINA 1.3: the next increment in molecular docking with deep learning. J Cheminform. 2025;17:28. doi:10.1186/s13321-025-00973-x", "6장 도킹 (v1.3.3)"],
    ["7", "Swanson K, et al. ADMET-AI: A machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics. 2024. doi:10.1093/bioinformatics/btae416", "8장 ADMET"],
    ["8", "Loeffler HH, He J, Tibo A, Janet JP, Voronov A, Mervin LH, Engkvist O. Reinvent 4: Modern AI–driven generative molecule design. J Cheminform. 2024;16:20. doi:10.1186/s13321-024-00812-5", "9장 생성"],
], title="표 24. 참고문헌 (DOI 확인 2026-12-21)")
para(
    "논문이 없는 출처는 다음과 같다. RDKit은 공식 문서 rdkit.org(1·3단계), REINVENT prior "
    "가중치는 Zenodo 10.5281/zenodo.15641297, ChEMBL 37 배포본은 릴리스 노트다. "
    "단백질·화합물 출처 URL은 표 3에 있다."
)

# ===== 분량 점검 =====
print("="*60)
print("섹션별 분량 점검 (본문자 / 표 / 그림)")
print("="*60)
hdr = f"{'섹션':<18}{'본문자':>8}{'상한':>8}{'표':>6}{'상한':>6}{'그림':>6}{'상한':>6}  판정"
print(hdr)
tot_txt = tot_t = tot_f = 0
violations = []
for name, (tmax, tmax_t, fmax) in SECTION_LIMITS.items():
    c = counts[name]
    txt, tbl, fig = c["text"], c["tables"], c["figures"]
    tot_txt += txt
    tot_t += tbl
    tot_f += fig
    tjud = "OK" if tbl <= tmax_t else "초과"
    fjud = "OK" if fig <= fmax else "초과"
    txtjud = "OK" if txt <= tmax else "초과"
    if txtjud == "초과" or tjud == "초과" or fjud == "초과":
        violations.append(name)
    jud = "초과" if (txtjud=="초과" or tjud=="초과" or fjud=="초과") else "OK"
    print(f"{name:<18}{txt:>8}{tmax:>8}{tbl:>6}{tmax_t:>6}{fig:>6}{fmax:>6}  {jud}")
print("-"*60)
print(f"{'합계':<18}{tot_txt:>8}{11250:>8}{tot_t:>6}{24:>6}{tot_f:>6}{9:>6}")
print("="*60)
print(f"본문자 총합: {tot_txt} / 11250")
print(f"표 총합: {tot_t} / 24")
print(f"그림 총합: {tot_f} / 9")
if violations:
    print("초과 섹션:", ", ".join(violations))
    print("→ 저장하지 않고 그 섹션을 줄여야 한다.")
    sys.exit(2)
else:
    print("모든 섹션이 상한 이내. 저장 가능.")

# 저장
out = os.path.join(ROOT, "report", "final.docx")
doc.save(out)
print()
print(f"저장: {out}")
print("저장 완료.")
