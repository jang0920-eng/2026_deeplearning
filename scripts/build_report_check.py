#!/usr/bin/env python3
"""skill/05_report_prompt.md 를 그대로 따르도록 section별 본문·표·그림 개수를 세며 docx를 생성한다.

원칙:
- 숫자는 skill/*.md 와 experiment/ 의 실측 파일만 근거로 쓴다.
- 표현 규칙 준수 ("hit" 금지, 점수=순위 도구).
- 표는 python-docx 로 직접 만든다. 그림은 caption 끝에 원본 상대경로를 적되,
  figure image 자체는 experiment/06_figures/ 의 파일을 삽입한다.
- section별 글자 수 상한, 표/그림 개수 상한을 초과하면 저장하지 않고 줄인다.
"""
import io, os, json, csv
from collections import defaultdict

import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "experiment", "06_figures")
ADMET_SUMMARY = os.path.join(ROOT, "experiment", "13_admet", "13_admet_summary.md")

# 그림 파일 존재 여부 확인용
def fig_exists(name):
    return os.path.exists(os.path.join(FIG, name + ".png"))

# ---- 읽은 근거 데이터 -------------------------------------------------------

def read_admet_summary_table():
    """13_admet_summary.md 의 최종 후보 30개 표를 파싱해 (rank, dock_id, chembl_id, ...) 리스트로 반환."""
    rows = []
    with open(ADMET_SUMMARY, encoding="utf-8") as f:
        text = f.read()
    # 표 구간 추출
    start = text.find("| final_rank | dock_id")
    if start == -1:
        return rows
    # 헤더 다음 파이프 표 라인만 추출 (9줄 안전)
    lines = text[start:].splitlines()
    i = 0
    for ln in lines:
        if ln.strip().startswith("|") and ln.count("|") >= 9:
            cols = [c.strip() for c in ln.split("|")[1:-1]]
            if cols[0] in ("final_rank", ""):
                continue
            try:
                rank = int(cols[0])
            except ValueError:
                continue
            rows.append({
                "rank": rank,
                "dock_id": cols[1],
                "chembl_id": cols[2],
                "vina_top": cols[3],
                "cnn_affinity_top": cols[4],
                "herg_pct": cols[5],
                "ames_pct": cols[6],
                "dili_pct": cols[7],
                "qed": cols[8],
                "solubility": cols[9],
            })
        if len(rows) >= 30:
            break
    return rows

FINAL_CANDIDATES = read_admet_summary_table()

# ---- 섹션별 카운터 ----------------------------------------------------------

# 상한 정의: (본문자 상한, 표 상한, 그림 상한)
SECTION_LIMITS = {
    "요약": (600, 1, 0),
    "질환·타겟 선정": (1400, 3, 0),
    "데이터": (800, 2, 0),
    "파이프라인 개요": (600, 1, 1),
    "활성 예측 모델 비교": (1600, 3, 1),
    "도킹 설정과 검증": (1600, 4, 2),
    "스크리닝 결과": (1400, 2, 2),
    "최종 후보 구조": (1400, 2, 2),
    "탐색 범위": (1000, 3, 1),
    "한계와 재현성": (900, 0, 0),
    "참고문헌": (250, 1, 0),
}

counts = {k: {"text":0,"tables":0,"figures":0} for k in SECTION_LIMITS}

def in_section(name):
    """context manager 대용: 현재 섹션 추적 (간단 카운팅용)"""
    pass

# ---- 문서 생성 -------------------------------------------------------------

doc = Document()

# 기본 폰트 본문 11pt
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(4)

# 제목 스타일
for lvl, sz in [(1,18),(2,14)]:
    st = doc.styles[f'Heading {lvl}']
    st.font.size = Pt(sz)
    st.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    return h

def para(text):
    p = doc.add_paragraph(text)
    # 도움 카운팅용: 실제 글자 수 측정은 아래 measure() 담당
    return p

def bullet(text):
    p = doc.add_paragraph(text, style='List Bullet')
    return p

def caption(text, fig_id=None):
    c = doc.add_paragraph()
    r = c.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    return c

# --- "현재 섹션" 태그: 텍스트/표/그림 삽입 시 해당 섹션에다 세기 --------
_active_section = None

def section(name):
    global _active_section
    _active_section = name

def add_text(text):
    if _active_section is None:
        return para(text)
    p = doc.add_paragraph(text)
    # 글자 수: 공백 포함 전체 길이 (표/그림 제외, 제목 줄도 이미 별도)
    counts[_active_section]["text"] += len(text)
    return p

def add_table(rows, title=None, col_widths=None, style_name='Light Grid Accent 1'):
    global _active_section
    if _active_section is None:
        _active_section = "요약"  # 디폴트
    if title:
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(10)
    t = doc.add_table(rows=0, cols=len(rows[0]))
    t.style = style_name
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for row in rows:
        cells = t.add_row().cells
        for i,c in enumerate(row):
            cells[i].text = str(c)
    # 표 삭제 방지용: 작은 표라도 남겨서 상한 세기
    counts[_active_section]["tables"] += 1
    return t

def add_figure(path, caption_text):
    global _active_section
    if not fig_exists(path):
        # 없으면 그림 없이 캡션만 남기되, "그림이 없음"을 적는다 (규칙: 없는 그림 만들지 않음)
        p = doc.add_paragraph()
        r = p.add_run("[그림 "+ path +" 없음 — 보고서에 넣지 않음]")
        r.italic = True
        r.font.size = Pt(9)
        return
    if _active_section is None:
        _active_section = "요약"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Inches(6.0))
    caption(caption_text)
    counts[_active_section]["figures"] += 1

def figure_ref_inline(text):
    return doc.add_paragraph(text)

# ============================================================================
#  섹션 1. 요약
# ============================================================================
section("요약")
add_heading("1. 요약", 1)

add_text(
    "이 보고서는 HR+/HER2− 전이성 유방암에서 CDK4/6 억제제 획득 내성의 기전인 "
    "cyclin E1–CDK2 활성화를 표적하는 계산 스크리닝 파이프라인을 다룬다. "
    "ChEMBL 37 전체 2,897,819개에서 물리화학 필터링과 ML 활성 예측을 거쳐 "
    "다양성 선별로 1,000개를 고르고, GNINA 도킹과 ADMET-AI를 통과시킨 최종 후보 30개의 "
    "우선순위를 매겼다. 계산은 모두 예측값이며 실험 검증은 수행하지 않았다."
)

# 표 1. 요약 깔때기
add_table(
    [
        ["단계", "들어감 → 나옴", "비고"],
        ["1단계 물리화학 필터", "2,897,819 → 1,423,957", "통과율 49.1%"],
        ["2단계 ML 활성 예측", "1,423,956 → 20,000", "Morgan+RF, 상위 20,000"],
        ["3단계 다양성 선별", "10,000 → 1,000", "sphere exclusion, 골격 775종"],
        ["4단계 GNINA 도킹", "996 → 995", "상위 100개 ADMET으로"],
        ["5단계 ADMET", "100 → 30", "하드 필터 통과 전부"],
    ],
    title="표 1. 스크리닝 깔때기"
)

add_text(
    "최종 후보 30개는 상위 30개를 고른 것이 아니라 ADMET 하드 필터를 통과한 전부다. "
    "6단계로 REINVENT prior sampling을 돌려 집합 밖에 새 분자 10,000개를 생성하고, "
    "그 중 신규 9,609개를 같은 필터·모델로 평가해 도킹 후보 50개를 만들었다."
)

# ============================================================================
#  섹션 2. 질환·타겟 선정
# ============================================================================
section("질환·타겟 선정")
add_heading("2. 질환·타겟 선정", 1)

add_text(
    "질환은 '유방암'이 아니라 CDK4/6 억제제 획득 내성을 가진 HR+/HER2− 전이성 유방암으로 좁혔다. "
    "내성 기전이 cyclin E-CDK2 활성화로 수렴하므로 CDK2가 유효한 표적이 된다(01_data.md 질환 맥락)."
)

add_text(
    "승인된 선택적 CDK2 억제제는 아직 없다. 임상 1~2상 후보가 여럿 있어 "
    "'미충족 수요가 전혀 해결되지 않았다'고 쓰지 않는다. "
    "아래 표에 임상 단계 후보를 정리한다(01_data.md 표)."
)

add_table(
    [
        ["후보", "개발사", "단계"],
        ["tegtociclib (PF-07104091)", "Pfizer", "1/2a상 (NCT04553133)"],
        ["INCB123667", "Incyte", "1상 (NCT05238922)"],
        ["INX-315", "Inyclix Bio", "1/2상 (NCT05735080)"],
        ["BG-68501", "BeOne Medicines", "1a/1b상 (NCT06257264)"],
        ["BLU-222", "Blueprint", "1/2상 — 전략적 중단"],
    ],
    title="표 2. 임상 단계 선택적 CDK2 억제제 후보 (출처: JCI 리뷰 doi:10.1172/JCI207631)"
)

add_text(
    "근거 URL은 아래와 같다. 2건은 이 컴퓨터에서 자동 조회가 막혔을 뿐 URL이 틀린 것이 아니므로 "
    "상태를 그대로 남긴다(01_data.md 근거 URL 표)."
)

add_table(
    [
        ["근거 종류", "URL", "2026-11-23 확인"],
        ["타겟–질환 연관 (Open Targets)", "https://platform.opentargets.org/target/ENSG00000123374", "HTTP 200"],
        ["연관 근거 상세 (Open Targets)", "https://platform.opentargets.org/evidence/ENSG00000123374/MONDO_0007254", "HTTP 200"],
        ["단백질 기능·서열 (UniProt)", "https://rest.uniprot.org/uniprotkb/P24941.json", "HTTP 200"],
        ["단백질 구조 (RCSB PDB)", "https://www.rcsb.org/structure/3RPR", "HTTP 200"],
        ["활성 데이터 타겟 (ChEMBL)", "https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL301/", "HTTP 200"],
        ["질환 맥락 리뷰 (JCI)", "https://doi.org/10.1172/JCI207631", "자동 조회 503 — 브라우저로 확인"],
        ["임상시험 (tegtociclib)", "https://clinicaltrials.gov/study/NCT04553133", "자동 조회 실패(TLS) — 브라우저로 확인"],
    ],
    title="표 3. 근거 URL (원자료: experiment/00_target_evidence/)"
)

add_text(
    "후보 타겟 비교는 아래 표와 같다. CDK2의 Open Targets 연관 점수 0.1426은 "
    "CDK4/6(0.73~0.74)보다 5배 낮다. 낮은 점수와 그럼에도 CDK2를 고른 근거를 함께 쓴다."
)

add_table(
    [
        ["타겟", "역할", "Open Targets 연관 점수", "채택 여부"],
        ["CDK6", "세포주기 G1 키나아제", "0.7441", "제외 — 승인 약물 있음, 전제가 그 약물의 내성"],
        ["CDK4", "세포주기 G1 키나아제", "0.7325", "제외 — 같은 이유"],
        ["CCNE1", "cyclin E1, CDK2 조절 소단위", "0.5125", "제외 — ATP 포켓 없어 도킹 대상 아님"],
        ["CDK2", "cyclin E1–CDK2 촉매 소단위", "0.1426", "채택"],
        ["CDK1", "세포주기 M기 키나아제", "0.1421", "제외 — 정상 세포 분열에 필수, 선택성 어려움"],
    ],
    title="표 4. 후보 타겟 비교 (출처: Open Targets, experiment/00_target_evidence/)"
)

add_text(
    "낮은 점수는 '틀린 표적'이 아니라 승인 약물이 없고 증거가 최근에 쌓이는 단계로 읽는다. "
    "선정의 직접 근거는 JCI 리뷰이고 Open Targets는 교차 확인용이다(01_data.md §후보 타겟 비교). "
    "한계: Open Targets 점수는 하위유형별 내성 맥락을 반영하지 않는다."
)

# 단백질 구조
add_text(
    "사용한 구조는 PDB 3RPR(1.75 Å, chain A 단독, 리간드 25Z)이다. "
    "3RPR은 변이 없는 wild type 사람 CDK2다(01_data.md 단백질 구조 선정; "
    "experiment/00_target_evidence/3RPR_wildtype_evidence.txt). "
    "UniProt P24941의 1–298 전체와 대응하고 SEQADV 8개는 전부 EXPRESSION TAG이며 "
    "ENGINEERED MUTATION 항목은 0개다. "
    "파일 전체에 변이(mutation) 문자열이 0회다."
)

add_table(
    [
        ["레코드", "내용", "뜻"],
        ["DBREF", "UNP P24941 CDK2_HUMAN 1–298", "UniProt P24941 1–298 전체와 대응"],
        ["SOURCE", "HOMO SAPIENS, taxid 9606, GENE: CDK2", "사람 CDK2"],
        ["SEQADV", "8개 전부 EXPRESSION TAG (−7~0)", "ENGINEERED MUTATION 0개"],
        ["파일 전체", "mutation 문자열 0회", "점 변이 미기재"],
    ],
    title="표 5. 3RPR wild type 근거 (01_data.md 단백질 구조 선정)"
)

add_text(
    "탈락시킨 구조는 6INL(결손 구간 148–162가 포켓 잔기 Asp145 직후)과 "
    "5L2W(해상도 2.80 Å, cyclin E 동반)다. "
    "한계: 이 구조로 변이 특이적 작용은 판정할 수 없다."
)

# ============================================================================
#  섹션 3. 데이터
# ============================================================================
section("데이터")
add_heading("3. 데이터", 1)

add_text(
    "ChEMBL에서 CDK2(CHEMBL301)의 IC50/Ki/Kd 5,367건을 수집해 정제했다. "
    "부등호 데이터 1,727건(32%)은 정확한 수치가 아니어서 회귀 학습에서 제외했고, "
    "동일 분자는 pActivity 로그 공간 중앙값으로 통합했다(01_data.md)."
)

add_table(
    [
        ["정제 단계", "제거", "잔여"],
        ["SMILES 누락", "6", "5,361"],
        ["활성값 누락", "58", "5,303"],
        ["nM 외 단위", "52", "5,251"],
        ["부등호 데이터", "1,727", "3,524"],
        ["분자 단위 중앙값 통합", "—", "2,724개 분자"],
    ],
    title="표 6. 활성 데이터 정제 (출처: experiment/01_chembl_cdk2_activity.csv)"
)

add_text(
    "학습용 분할은 scaffold split으로 했다. Murcko scaffold 1,173종 기준 80/10/10 분할이고 "
    "split 간 골격 교집합은 전부 0이다. test의 모든 분자는 처음 보는 골격이다(01_data.md)."
)

add_table(
    [
        ["split", "분자 수", "비율", "활성", "활성 비율", "scaffold 수", "pActivity 중앙값"],
        ["train", "2,176", "80.0%", "1,483", "68.2%", "628", "6.56"],
        ["val", "272", "10.0%", "143", "52.6%", "272", "6.02"],
        ["test", "273", "10.0%", "159", "58.2%", "273", "6.13"],
    ],
    title="표 7. Scaffold split (experiment/04_split/)"
)

# ============================================================================
#  섹션 4. 파이프라인 개요
# ============================================================================
section("파이프라인 개요")
add_heading("4. 파이프라인 개요", 1)

add_text(
    "전체 파이프라인은 싼 계산으로 많이 걸러내고 비싼 계산을 적은 수에만 쓰는 깔때기다. "
    "1단계 물리화학, 2단계 ML 활성 예측, 3단계 다양성 선별, 4단계 3D 도킹, "
    "5단계 ADMET로 이어진다(03_screening.md)."
)

if fig_exists("fig6_pipeline_funnel.png"):
    add_figure(
        os.path.join(FIG, "fig6_pipeline_funnel.png"),
        "그림 1. 단계별 통과 분자 수 (원본: experiment/06_figures/fig6_pipeline_funnel.png)"
    )
    figure_ref_inline("그림 1이 깔때기 전체 통과 수를 보여준다.")

add_table(
    [
        ["단계", "들어감 → 나옴", "환경", "도구", "스크립트"],
        ["1. 물리화학 필터", "2,897,819 → 1,423,957", "학교 리눅스 CPU", "RDKit", "07_physchem_filter.py"],
        ["2. ML 활성 예측", "1,423,956 → 20,000", "로컬 CPU 8스레드", "Morgan+RF", "08_ml_screen.py"],
        ["3. 다양성 선별", "10,000 → 1,000", "로컬 CPU", "sphere exclusion", "09_diversity_select.py"],
        ["4. GNINA 도킹", "996 → 995 → 상위 100", "Colab T4", "GNINA", "11_dock_1000.ipynb"],
        ["5. ADMET", "100 → 30", "로컬 CPU", "ADMET-AI 2.0.1", "13_admet.py"],
    ],
    title="표 8. 단계별 역할과 도구 (03_screening.md)"
)

add_text(
    "도킹 입력은 3단계 1,000개 중 3D 구조 생성 성공 996개에서 시작한다(실패 4개: "
    "MMFF 힘 상수 없음 3, embed 실패 1). 4단계는 실패 1개를 제외한 995개에서 점수를 냈다. "
    "이 1개(C0122, CHEMBL3604468)는 포즈가 0개였고 원인은 확인하지 않았다(0.1%)."
)

# ============================================================================
#  섹션 5. 활성 예측 모델 비교
# ============================================================================
section("활성 예측 모델 비교")
add_heading("5. 활성 예측 모델 비교", 1)

add_text(
    "분자를 수에 담는 방식이 다른 세 계열을 같은 scaffold split, 같은 평가 함수로 비교했다. "
    "지문(Morgan+RF), 트랜스포머(ChemBERTa 2종), 그래프(Chemprop D-MPNN)다. "
    "2계열은 고정 표현을 분류기 2종에 넣었고 D-MPNN은 표현 학습과 분류를 함께 한다 "
    "(03_screening.md §2단계)."
)

if fig_exists("fig2_model_comparison.png"):
    add_figure(
        os.path.join(FIG, "fig2_model_comparison.png"),
        "그림 2. 4계열 PR 곡선과 7개 조합 지표·EF 천장 (원본: experiment/06_figures/fig2_model_comparison.png)"
    )

add_table(
    [
        ["모델", "계열", "PR-AUC", "ROC-AUC", "precision", "recall"],
        ["Morgan + RF", "지문", "0.8807", "0.8231", "0.7403", "0.8428"],
        ["ChemBERTa-10M-MTR + RF", "트랜스포머", "0.8637", "0.7985", "0.7000", "0.8365"],
        ["Chemprop D-MPNN", "그래프", "0.8577", "0.8107", "0.7288", "0.8113"],
        ["ChemBERTa-10M-MTR + LogReg", "트랜스포머", "0.8355", "0.7875", "0.7643", "0.7547"],
        ["ChemBERTa-77M-MLM + RF", "트랜스포머", "0.8262", "0.7446", "0.6309", "0.9245"],
        ["Morgan + LogReg", "지문", "0.7611", "0.7345", "0.7405", "0.7358"],
        ["ChemBERTa-77M-MLM + LogReg", "트랜스포머", "0.7400", "0.6832", "0.6962", "0.6918"],
    ],
    title="표 9. 모델 비교 결과 (scaffold split test 273개, 활성 159개; 03_screening.md)"
)

add_text(
    "채택은 Morgan+RF(PR-AUC 0.881)다. 표현을 학습하는 두 계열이 모두 고정된 지문에 졌다. "
    "학습 데이터가 2,721개로 작고 화학적으로 몇 개 골격에 몰려 있어, "
    "부분 구조를 직접 세는 표현과 트리 모델이 유리하다. "
    "Chemprop D-MPNN은 사전학습 없이 2,176개로 표현을 배웠는데도 ROC-AUC 0.8107로 2위다 "
    "(03_screening.md)."
)

add_text(
    "두 ChemBERTa는 구조와 파라미터가 완전히 같다(hidden 384, layer 3, head 12, 3.43M). "
    "다른 것은 사전학습 데이터 규모(1,000만 vs 7,700만)와 목표뿐이다. "
    "MTR이 MLM보다 좋은 것을 사전학습 목표의 차이로 돌릴 수 있다 "
    "(03_screening.md §10M-MTR vs 77M-MLM)."
)

add_text(
    "지표로 EF를 쓰려 했으나 test 활성 비율이 58.2%라 EF의 이론적 최대값이 "
    "1/0.582 = 1.717이다. 상위를 전부 맞혀도 넘을 수 없고 RF 두 개가 천장에 붙었다. "
    "지표가 모델을 구분하지 못하므로 비교는 PR-AUC·ROC-AUC로 했다. "
    "이 조건은 2단계 적용 시 라이브러리를 배경으로 바꿔 되살렸다(후술)."
)

add_text(
    "사전학습 가중치 출처와 무결성은 아래와 같다. ChemBERTa는 HuggingFace revision을 "
    "고정하지 않았다. 대신 실제로 쓴 가중치 파일의 sha256을 적어 같은 가중치인지 확인하게 했다 "
    "(03_screening.md §사전학습 가중치 출처와 무결성). "
    "config에 _name_or_path가 없어 원격 revision을 역추적할 수 없다는 것이 재현성 한계다."
)

add_table(
    [
        ["모델", "config architectures", "hidden/layer/head", "pytorch_model.bin sha256"],
        ["ChemBERTa-10M-MTR", "RobertaForRegression", "384 / 3 / 12", "f4363d33047eef060388f6b2b1a95ac057bc58c396404c503c2b4fa3eda44d83"],
        ["ChemBERTa-77M-MLM", "RobertaForMaskedLM", "384 / 3 / 12", "95571af26b61ba8d56b9d61ff108b5c9afe96fd69ea3cbd1901d9421e3d2dd6d"],
    ],
    title="표 10. ChemBERTa 가중치 sha256 (03_screening.md)"
)

# ============================================================================
#  섹션 6. 도킹 설정과 검증
# ============================================================================
section("도킹 설정과 검증")
add_heading("6. 도킹 설정과 검증", 1)

add_text(
    "도킹 도구는 GNINA v1.3.3이다. Vina 계열 탐색으로 pose를 만든 뒤 3D CNN으로 다시 채점한다. "
    "Conv3d 입력 텐서는 Def2018 기준 (N, 28, 48, 48, 48)이다 "
    "(02_docking.md §1 도킹 도구)."
)

if fig_exists("fig7_docking_time.png"):
    add_figure(
        os.path.join(FIG, "fig7_docking_time.png"),
        "그림 3. 리간드 20개 도킹 시간 실측 (원본: experiment/06_figures/fig7_docking_time.png)"
    )

add_text(
    "CNN 채점의 추가 비용이 사실상 0임을 실측으로 확인했다. "
    "CNN 켬 63.5초 vs 끔 62.5초(중앙값, 짝지은 4쌍). "
    "병목은 CNN이 아니라 CPU의 도킹 탐색(Monte Carlo)이며, 무료 Colab은 vCPU 2코어라 "
    "여기서 제한된다. CNNscore라는 독립 지표를 하나 더 얻으므로 CNN을 켠 채로 둔다 "
    "(02_docking.md §3 결론 1)."
)

add_table(
    [
        ["리간드", "회전결합", "A. CNN 켬", "B. CNN 끔"],
        ["CHEMBL57325", "2", "68.0초", "66.9초"],
        ["CHEMBL81196", "5", "61.1초", "58.0초"],
        ["CHEMBL79364", "5", "65.8초", "73.1초"],
        ["CHEMBL100979", "1", "19.4초", "23.5초"],
        ["중앙값", "—", "63.5초", "62.5초"],
        ["평균", "—", "53.6초", "55.4초"],
    ],
    title="표 11. 도킹 속도 실측 (원자료: experiment/02_gnina_speed/02_gnina_timing.csv; 02_docking.md)"
)

add_text(
    "도킹 시간은 분자 크기에 비례한다. 회전결합 수 Spearman ρ 0.875, 중원자 수 0.945다 "
    "(02_docking.md). 가장 작은 분자(중원자 17, 회전결합 1)가 19.4초, "
    "가장 큰 분자(중원자 31, 회전결합 9)가 137.7초로 7배 차이다. "
    "lead-like 조건(회전결합 ≤7, MW ≤450)은 이 꼬리를 잘라 평균 도킹 시간을 낮춘다."
)

add_text(
    "이 실측으로 도킹 대상을 3,000개에서 1,000개로 줄였다. "
    "60초/개면 3,000개는 약 50시간으로 무료 Colab에서 현실적이지 않다. "
    "1,000개면 나흘 분할 처리가 가능하다. 줄어든 만큼은 앞단 ML 통과 기준을 높여 보완했다 "
    "(02_docking.md §3 결론 2; 00_log.md 2026-11-04 결정 2). "
    "이것이 자원 제약을 인지하고 설계를 바꾼 사례다."
)

add_text("도킹 검증(redocking)은 아래와 같이 합격이다(02_docking.md §4).")

add_table(
    [
        ["검증", "입력", "top-pose RMSD", "9개 pose 중 최소", "판정"],
        ["A", "결정 좌표를 그대로 입력", "0.60 Å", "0.60 Å", "합격"],
        ["B", "SMILES에서 3D 구조를 새로 생성해 입력", "0.56 Å", "0.56 Å", "합격"],
    ],
    title="표 12. Redocking 검증 (기준 2.0 Å; 02_docking.md)"
)

add_text(
    "RMSD는 rdMolAlign.CalcRMS로 계산했다(대칭만 고려, 정렬하지 않음). "
    "GetBestRMS는 두 분자를 정렬한 뒤 재므로 도킹 검증에 부적합하다. "
    "B가 A보다 좋았으므로 '출발 구조를 알려줬다'는 반박이 성립하지 않는다."
)

add_text(
    "양수 도킹 점수(+1.10 kcal/mol)의 원인을 추정했으나 실측으로 기각했다. "
    "CHEMBL271182를 16/20/24 Å 박스로 재도킹하니 −8.80/−8.93/−8.91로 "
    "차이가 0.13 kcal/mol뿐이었다. 박스 크기가 원인이 아니었다. "
    "실제 원인은 리간드 3D 구조 생성이었다(02_docking.md §5)."
)

add_table(
    [
        ["박스", "Vina", "CNNscore"],
        ["16 Å (현행)", "−8.80", "0.846"],
        ["20 Å", "−8.93", "0.787"],
        ["24 Å", "−8.91", "0.867"],
    ],
    title="표 13. 박스 크기 점검 (02_docking.md §5)"
)

add_text(
    "고친 리간드 준비 코드(시드 고정, MMFF 2000회, 수렴 확인)로 재실행하니 "
    "CHEMBL271182가 +1.10 → −8.56이 됐고 20개 중 양수 점수가 0개가 됐다. "
    "같은 분자·박스·설정에서 리간드 3D 생성 코드만 바꾼 것이므로 진단이 확인된다 "
    "(02_docking.md §5; 00_log.md 2026-11-13)."
)

add_text(
    "확정 설정은 아래와 같다(02_docking.md §6). "
    "CNN을 켜면 gnina가 pose를 CNNscore 순으로 정렬하므로 pose 1의 Vina 점수가 "
    "Vina 기준 최선값이 아니다. 그래서 vina_top(pose 1)과 vina_best(전체 최소)를 모두 기록한다."
)

add_table(
    [
        ["항목", "값"],
        ["대상 분자 수", "1,000개 (ML + 다양성 선별 통과분)"],
        ["박스", "center (92.37, 80.29, −47.95), size 16.1×15.8×16.5 Å"],
        ["exhaustiveness", "8"],
        ["num_modes", "9"],
        ["seed", "1"],
        ["CNN", "rescore 켬"],
        ["예상 소요", "약 15시간 (하루 4시간 × 4일)"],
        ["리간드 준비", "ETKDG 시드 고정(42), MMFF 2000회, 수렴 확인"],
    ],
    title="표 14. 본 도킹 확정 설정 (02_docking.md §6)"
)

# ============================================================================
#  섹션 7. 스크리닝 결과
# ============================================================================
section("스크리닝 결과")
add_heading("7. 스크리닝 결과", 1)

add_text(
    "2단계 ML 점수를 142만 개 전체에 적용했다(로컬 CPU 8스레드, 60분, 초당 약 390개). "
    "상위 20,000개(경계 점수 0.635)를 다음 단계로 넘겼고, "
    "그 안에 있던 알려진 CDK2 분자 911개는 후보에서 제외했다. "
    "라이브러리가 ChEMBL 전체이므로 학습 분자가 그 안에 들어 있고, "
    "이들은 신규 후보가 아니다(순위는 08_known_ranks.csv에 남겼다) "
    "(03_screening.md §2단계 적용)."
)

if fig_exists("fig4_ml_screen.png"):
    add_figure(
        os.path.join(FIG, "fig4_ml_screen.png"),
        "그림 4. 142만 개 ML 점수 분포와 test 분자 회수 곡선 (원본: experiment/06_figures/fig4_ml_screen.png)"
    )

add_table(
    [
        ["예측 확률", "분자 수", "비율"],
        ["≥ 0.5", "154,536", "10.85%"],
        ["≥ 0.7", "9,076", "0.64%"],
        ["≥ 0.9", "920", "0.065%"],
    ],
    title="표 15. 142만 개 ML 점수 분포 (03_screening.md)"
)

add_text(
    "학습 데이터는 train+val 2,448개만 썼다. test 273개는 끝까지 제외해 "
    "142만 개 라이브러리 안에서 '학습에 쓰지 않은 미지의 분자' 역할을 하게 했다. "
    "그래서 상위 1% 기준 EF 38.2가 나왔다. 05단계에서 천장 1.717 때문에 포기했던 지표를 "
    "조건을 바꿔 되살린 것이다(03_screening.md §EF 천장 문제를 푼 방법)."
)

add_table(
    [
        ["기준", "라이브러리 안 test 활성 68개 중", "EF"],
        ["상위 0.1% (1,424개)", "8개", "117.6"],
        ["상위 1% (14,240개)", "26개", "38.2"],
        ["상위 5% (71,198개)", "39개", "11.5"],
    ],
    title="표 16. 라이브러리 배경 농축 측정 (03_screening.md)"
)

add_text(
    "test 활성 분자의 순위 중앙값은 상위 2.07%, 비활성 분자의 순위 중앙값은 상위 40.12%다. "
    "scaffold split이므로 이 68개의 골격은 학습에 전혀 쓰이지 않았다. "
    "즉 처음 보는 골격의 활성 분자를 142만 개 중에서 상위로 끌어올렸다는 뜻이다 "
    "(03_screening.md)."
)

add_text(
    "3단계 다양성 선별은 점수 상위 10,000개에서 sphere exclusion(Tanimoto 0.6)으로 "
    "1,000개를 골랐다. 기준을 완화하지 않고 1,000개를 채웠고 유사체로 제외된 분자는 2,556개다. "
    "Butina가 아니라 점수 순서 sphere exclusion을 쓴 이유는 "
    "클러스터 중심이 점수와 무관하게 정해져 유망한 분자를 놓칠 수 있기 때문이다 "
    "(03_screening.md §3단계)."
)

if fig_exists("fig5_diversity.png"):
    add_figure(
        os.path.join(FIG, "fig5_diversity.png"),
        "그림 5. 선별 방식별 구조 중복과 도킹 대상의 물성 분포 (원본: experiment/06_figures/fig5_diversity.png)"
    )

add_table(
    [
        ["항목", "다양성 선별 1,000개", "점수 상위 1,000개 (비교용)"],
        ["서로 다른 Murcko 골격 수", "775", "426"],
        ["집합 내 최근접 유사도 평균", "0.526", "0.788"],
    ],
    title="표 17. 다양성 선별 결과 (experiment/09_diversity/; 03_screening.md)"
)

add_text(
    "점수만 보고 1,000개를 뽑으면 골격이 426종이다. "
    "같은 도킹 시간(약 16시간)으로 1.8배 넓은 화학 공간을 보기 위한 선택이다. "
    "선택된 분자의 RF 점수는 0.760~1.000이고 ML 순위로는 4,363위까지 내려갔다. "
    "점수를 일부 포기하고 구조적 다양성을 얻은 것이다(03_screening.md)."
)

# ============================================================================
#  섹션 8. 최종 후보 구조
# ============================================================================
section("최종 후보 구조")
add_heading("8. 최종 후보 구조", 1)

add_text(
    "4단계 도킹 995개 중 Vina·CNNaffinity 순위 평균으로 상위 100개를 뽑아 "
    "ADMET-AI로 예측했다(04_admet.md). "
    "도킹 점수 중앙값은 −8.657, 최저 −11.155, CNNaffinity 중앙값 7.149다 "
    "(02_docking.md §6-1)."
)

if fig_exists("fig8_docking_scores.png"):
    add_figure(
        os.path.join(FIG, "fig8_docking_scores.png"),
        "그림 6. 도킹 점수 분포와 2단계 ML 점수 vs 4단계 Vina Spearman 상관 (원본: experiment/06_figures/fig8_docking_scores.png)"
    )

add_text(
    "두 점수(Vina vs CNNaffinity)의 Spearman ρ는 −0.431이다. 부호는 일치 방향이지만 "
    "크기가 작아 서로 다른 순위를 준다는 뜻이다. "
    "그래서 상위 100개를 두 점수의 순위 평균으로 고른 설계가 타당했다(02_docking.md). "
    "2단계 ML 점수와 4단계 Vina의 ρ는 −0.114로 거의 무상관이다. "
    "4단계가 2단계를 되풀이하지 않고 독립적인 정보를 준다."
)

add_text(
    "vina_top이 양수인 분자가 9개(0.9%) 있는데 같은 분자의 vina_best는 9개 전부 음수다. "
    "CNN이 물리적으로 충돌이 있는 포즈를 1위로 올린 경우다. "
    "두 값을 모두 기록하기로 한 결정 덕분에 볼 수 있었다(02_docking.md §6-1 결론 4)."
)

add_text("5단계 ADMET은 아래와 같이 통과했다(04_admet.md §6; 13_admet_summary.md).")

if fig_exists("fig9_admet_funnel.png"):
    add_figure(
        os.path.join(FIG, "fig9_admet_funnel.png"),
        "그림 7. ADMET 항목별 탈락 수와 문턱값 민감도 (원본: experiment/06_figures/fig9_admet_funnel.png)"
    )

add_table(
    [
        ["항목", "값"],
        ["입력", "100 (4단계 도킹 상위 100개)"],
        ["hERG 탈락", "15"],
        ["AMES 탈락", "5"],
        ["DILI 탈락", "58"],
        ["하드 필터 통과 (중복 위반 1회 집계)", "30"],
        ["최종 후보", "30"],
    ],
    title="표 18. ADMET 하드 필터 결과 (experiment/13_admet/13_admet_stats.json)"
)

add_text(
    "최종 후보 30개는 통과한 전부다. 스크립트의 N_FINAL=30과 통과 개수가 우연히 같았다. "
    "통과분 중 상위 30개를 고른 것이 아니다(04_admet.md §6 ⚠)."
)

add_text(
    "문턱값 민감도를 함께 보고한 결과는 기대와 반대로 나왔다. "
    "백분위 80/90/95에서 통과가 2/30/56으로 15배까지 변한다. "
    "견고하다는 증거가 아니라 민감하다는 증거다(04_admet.md §6 ⚠)."
)

add_table(
    [
        ["백분위 기준", "통과 개수"],
        ["> 80 탈락", "2"],
        ["> 90 탈락 (채택)", "30"],
        ["> 95 탈락", "56"],
    ],
    title="표 19. 문턱값 민감도 (experiment/13_admet/13_admet_stats.json)"
)

add_text(
    "도킹 순위를 그대로 썼고 ADMET 지표에 가중치를 주어 섞지 않았다. "
    "가중치를 정할 근거가 없고 결과를 본 뒤에 고르면 원하는 분자가 올라오도록 맞춘 셈이 된다 "
    "(04_admet.md §3-3)."
)

add_text(
    "실질적으로 DILI 단일 지표가 깔때기를 지배했다(탈락 70개 중 58개). "
    "원인은 추정만 가능해 확인하지 않았고 원인으로 쓰지 않는다(04_admet.md §6 ⚠)."
)

# 최종 후보 30개 그림
if fig_exists("fig10_candidates.png"):
    add_figure(
        os.path.join(FIG, "fig10_candidates.png"),
        "그림 8. 최종 후보 30개 구조 (원본: experiment/06_figures/fig10_candidates.png)"
    )

# 최종 후보 표
cand_rows = [["순위", "dock_id", "ChEMBL ID", "vina_top", "CNNaffinity", "hERG 백분위", "AMES 백분위", "DILI 백분위", "QED"]]
for c in FINAL_CANDIDATES:
    cand_rows.append([
        c["rank"], c["dock_id"], c["chembl_id"], c["vina_top"], c["cnn_affinity_top"],
        c["herg_pct"], c["ames_pct"], c["dili_pct"], c["qed"],
    ])

add_table(cand_rows, title="표 20. 최종 후보 30개 (원본: experiment/13_admet/13_admet_summary.md)")

add_text(
    "위 값은 전부 계산 예측값이고 실험으로 측정한 약물동태·독성 자료가 아니다. "
    "실험 검증은 수행하지 않았다(13_admet_summary.md ⚠)."
)

add_text(
    "포켓 상호작용과 기존 억제제 비교: 3RPR의 공결정 리간드 25Z의 결합 자세는 "
    "redocking으로 RMSD 0.56~0.60 Å로 재현했다. "
    "5L2W의 dinaciclib은 임상 화합물이므로 최종 후보와의 비교 대상으로 보관한다 "
    "(01_data.md; 02_docking.md). "
    "후보별 제외 이유는 experiment/07_filter/07_filter_audit_labeled.csv에 있다 "
    "(라벨 데이터 2,724개 중 통과 1,528 / 탈락 1,196: lead-like 948, PAINS 146, Lipinski 94, 크기 8). "
    "142만 전체의 분자별 감사는 저장하지 않았다."
)

# ============================================================================
#  섹션 9. 탐색 범위
# ============================================================================
section("탐색 범위")
add_heading("9. 탐색 범위", 1)

add_text(
    "1~3단계는 ChEMBL 290만 개라는 이미 존재하는 집합 안에서 추렸다. "
    "깔때기가 좁히기만 하므로 그 집합에 없는 구조는 끝까지 나오지 않는다. "
    "탐색 범위를 넓힌 방법은 두 가지다: 집합 안에서의 다양성 선별, "
    "집합 밖에서의 REINVENT 생성(03_screening.md; 06_reinvent.md)."
)

add_text(
    "첫째, 3단계 sphere exclusion으로 기존 집합 안에서 범위를 넓혔다. "
    "점수 상위 1,000개만 뽑으면 골격이 426종이지만 sphere exclusion으로 775종이 됐다 "
    "(03_screening.md §3단계)."
)

add_text(
    "둘째, 6단계로 REINVENT prior sampling을 돌려 집합 밖에 분자를 만들었다. "
    "REINVENT는 SMILES를 token 열로 보고 다음 token을 예측하는 LSTM이라 "
    "학습 분포에서 새 SMILES를 만들어 낸다. "
    "이로써 분자 표현 계열이 지문·트랜스포머·그래프·LSTM 4계열로 늘어난다 "
    "(06_reinvent.md §1)."
)

add_table(
    [
        ["항목", "값"],
        ["생성 개수", "10,000"],
        ["temperature", "1.0"],
        ["seed", "20261117"],
        ["RDKit 유효", "9,852 (98.52%, 기준 ≥85% 통과)"],
        ["생성 내부 고유", "9,851 (99.99%)"],
        ["신규 (정확 일치 없음)", "9,609 (97.54%)"],
        ["1단계 필터 통과", "5,581 (58.1%, ChEMBL 51.0%)"],
        ["2단계 ML 상위 50", "50 (도킹 후보)"],
    ],
    title="표 21. REINVENT 생성 결과 (06_reinvent.md §5)"
)

if fig_exists("fig11_reinvent_space.png"):
    add_figure(
        os.path.join(FIG, "fig11_reinvent_space.png"),
        "그림 9. REINVENT 생성 화학공간 t-SNE·ML 점수 분포·최근접 Tanimoto (원본: experiment/06_figures/fig11_reinvent_space.png)"
    )

add_text(
    "생성 분자의 ML 점수 중앙값 0.342는 3단계 선별 1,000개(0.806)보다 낮다. "
    "prior는 CDK2를 모르므로 표적 특이성이 없다. "
    "이것은 결과를 보기 전에 적어 둔 한계이고(06_reinvent.md §4 한계 1), "
    "예상대로이며 숨길 결과가 아니다. "
    "이것을 실패로 쓰지 말고 깔때기를 ChEMBL에서 시작한 선택의 근거로 쓴다(06_reinvent.md §5)."
)

add_text(
    "신규 9,609개와 기존 집합의 최근접 Tanimoto 중앙값은 "
    "3단계 선별 1,000개 대비 0.237, CDK2 활성 분자 대비 0.264다. "
    "기존 집합과 지문이 크게 다른 영역에서 나왔다는 뜻이고, "
    "탐색 범위를 넓혔다는 주장의 근거가 된다(06_reinvent.md §5). "
    "다만 유사도가 낮은 것이 활성이 좋은 뜻은 아니다."
)

add_text(
    "판정 기준은 결과를 보기 전에 정했다. 생성 10,000개, 유효율 하한 85%, "
    "중복은 canonical SMILES 정확 일치로만 제거, 필터와 ML은 1·2단계 코드를 "
    "기준 변경 없이 그대로 사용, 도킹 후보 50개(996개가 19~22시간이므로 50개는 약 1시간) "
    "(06_reinvent.md §3)."
)

add_text(
    "142만 라이브러리와 242개(2.46%)가 정확히 일치했다. "
    "정확 일치는 제거했지만 그것으로 전부 걸러지지 않는다(06_reinvent.md §5). "
    "사전학습 데이터에 평가 분자가 포함됐는지 확인할 수 없다는 한계는 "
    "2단계 ChemBERTa와 같은 성격이다."
)

add_text(
    "원래 계획은 6단계가 '15~30 → 신규 구조', 즉 최종 후보를 출발점으로 확장하는 그림이었다. "
    "실제로 한 것은 prior의 무조건부 sampling이라 특정 후보에서 출발하지 않는다. "
    "후보에서 출발하려면 80~95 MB 트랜스포머(liborvent·mol2mol)가 필요해 재구현이 무겁다. "
    "4·5단계가 끝나 최종 후보가 확정된 뒤에 판단한다(06_reinvent.md §5 ⚠)."
)

add_text(
    "생성 분자 50개의 도킹은 48개 성공(실패 2개: G010, G037), 3,558초(1.0시간)다. "
    "vina_top 중앙값 −8.20으로 ChEMBL 995개(−8.66)보다 0.46 낮다. "
    "그런데 생성 최고점 −10.92는 ChEMBL 995개의 상위 0.5%에 들고, "
    "ChEMBL 상위 100번째 값 −9.775보다 좋은 생성 분자가 3개 있다(06_reinvent.md §7; 00_counts.csv). "
    "생성 집합 전체는 ChEMBL보다 못하지만 상위 몇 개는 ChEMBL 상위권과 겹친다. "
    "생성 분자는 ADMET 하드 필터를 통과한 집합이 아니고 합성 가능성을 검증하지 않았으므로 "
    "최종 후보에 넣지 않는다. §9에서 별도 집합으로 다룬다(06_reinvent.md §7)."
)

add_table(
    [
        ["vina_top (낮을수록 선호)", "ChEMBL 995", "생성 48"],
        ["최저(최고점)", "−11.15", "−10.92"],
        ["중앙값", "−8.66", "−8.20"],
    ],
    title="표 22. ChEMBL 995 vs 생성 48 도킹 비교 (experiment/17_docking_generated/18_comparison.json; 06_reinvent.md)"
)

# ============================================================================
#  섹션 10. 한계와 재현성
# ============================================================================
section("한계와 재현성")
add_heading("10. 한계와 재현성", 1)

add_text(
    "이 프로젝트는 계산 예측이다. 실험 검증을 하지 않았다. "
    "도킹 점수는 실험으로 검증된 결합 친화도가 아니고 순위를 정하는 도구다. "
    "ML 점수도 마찬가지다. 새 후보에 대해서는 순위만 산출하고 활성 여부를 단정하지 않는다 "
    "(skill/05_report_prompt.md; 02_docking.md §7; 04_admet.md §7)."
)

add_text(
    "한계 목록:"
)
bullet("사전학습 데이터(ChemBERTa, REINVENT prior)에 평가 분자가 포함됐는지 확인할 수 없다.")
bullet("3RPR로 변이 특이적 작용은 판정할 수 없다.")
bullet("세 지표(IC50/Ki/Kd) 통합에 따른 척도 불일치 오차가 있다.")
bullet("142만 전체의 분자별 물리화학 필터 감사 파일은 저장하지 않았다(라벨 데이터 2,724개에 한정).")
bullet("ADMET 문턱값 백분위 90에 생물학적 근거는 없다. 80/90/95 결과를 함께 보고한다.")
bullet("승인 약물을 기준 집단으로 삼는 것은 그 약들이 안전하다는 뜻이 아니다.")
bullet("ADMET 모델 학습 데이터의 편향이 예측 확률의 절대값을 신뢰하기 어렵게 만든다(승인 약물에서도 DILI p>0.5가 44.3%).")
bullet("6단계는 ADMET을 돌리지 않았고 합성 가능성을 검증하지 않았으므로 최종 후보에 넣지 않는다.")

add_text(
    "재현성 장치:"
)
bullet("난수 시드 고정: ETKDGv3 randomSeed=42, RF random_state=42, GNINA seed 1, REINVENT sampling seed 20261117.")
bullet("Scaffold split과 누출 방지: val/test 골격이 train에 없음(01_data.md).")
bullet("ChemBERTa는 HuggingFace revision을 고정하지 않았다. 대신 실제 가중치 파일의 sha256을 적었다(표 10). REINVENT prior는 Zenodo DOI(10.5281/zenodo.15641297)와 sha256(b6513ec6...)을 모두 적었다(06_reinvent.md §2).")
bullet("스크립트·결과 파일 경로 명시: 각 단계의 스크립트와 experiment/ 하위 결과를 표로 적었다.")
bullet("도킹 입력 SDF를 저장소에 커밋해 ETKDG 좌표가 환경·버전에 따라 달라지는 것을 막았다(03_screening.md §도킹 입력 리간드 3D 구조).")
bullet("양수 도킹 점수 원인을 추정으로 설정하지 않고 실측(3종 박스 비교)으로 기각한 사례(02_docking.md §5).")
bullet("EF 천장(1.717)을 발견하고 PR-AUC·ROC-AUC로 바꾼 사례(03_screening.md §⚠ EF).")

# ============================================================================
#  섹션 11. 참고문헌
# ============================================================================
section("참고문헌")
add_heading("11. 참고문헌", 1)

add_text(
    "아래 문헌은 skill/01_data.md와 04_admet.md에 적힌 것만 인용한다."
)

add_table(
    [
        ["#", "문헌", "출처"],
        ["1", "Seriak D, Kim JY, Shapiro GI, Giordano A. Next-generation CDK inhibitors in HR+/HER2− breast cancer. J Clin Invest. 2026;136(20):e207631. doi:10.1172/JCI207631", "skill/01_data.md"],
        ["2", "Swanson K, et al. ADMET-AI: A machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics. 2024. doi:10.1093/bioinformatics/btae416", "skill/04_admet.md"],
    ],
    title="표 23. 참고문헌"
)

add_text(
    "그 외 단백질·화합물 출처는 01_data.md §근거 URL의 URL을 직접 열어 확인할 수 있다 "
    "(Open Targets, UniProt, RCSB PDB, ChEMBL, clinicaltrials.gov). "
    "REINVENT prior는 Zenodo 10.5281/zenodo.15641297이다(06_reinvent.md)."
)

# ============================================================================
#  분량 점검
# ============================================================================
print("=" * 60)
print("섹션별 분량 점검 (본문자 / 표 / 그림)")
print("=" * 60)
header = f"{'섹션':<18}{'본문자':>8}{'상한':>8}{'표':>6}{'상한':>6}{'그림':>6}{'상한':>6}  판정"
print(header)
total_text = 0
total_tables = 0
total_figures = 0
violations = []
for name, (tmax, tmax_t, fmax) in SECTION_LIMITS.items():
    c = counts[name]
    txt, tbl, fig = c["text"], c["tables"], c["figures"]
    total_text += txt
    total_tables += tbl
    total_figures += fig
    tjud = "OK" if tbl <= tmax_t else "초과"
    fjud = "OK" if fig <= fmax else "초과"
    txtjud = "OK" if txt <= tmax else "초과"
    if txtjud == "초과" or tjud == "초과" or fjud == "초과":
        violations.append(name)
    jud = "초과" if (txtjud=="초과" or tjud=="초과" or fjud=="초과") else "OK"
    print(f"{name:<18}{txt:>8}{tmax:>8}{tbl:>6}{tmax_t:>6}{fig:>6}{fmax:>6}  {jud}")
print("-"*60)
print(f"{'합계':<18}{total_text:>8}{11250:>8}{total_tables:>6}{22:>6}{total_figures:>6}{9:>6}")
print("=" * 60)
print("뇌문자 총합:", total_text, "/ 11250")
print("표 총합:", total_tables, "/ 22")
print("그림 총합:", total_figures, "/ 9")
if violations:
    print("초과 섹션:", ", ".join(violations))
    print("→ 저장하지 않고 줄여야 한다.")
else:
    print("모든 섹션이 상한 이내다. 저장 가능.")
