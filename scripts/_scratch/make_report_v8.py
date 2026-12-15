# ⚠ 폐기된 생성 스크립트다 (12/15 표시). 돌리지 않는다.
# 보고서 재현 경로는 `scripts/generate_final_report.py` 하나뿐이다.
# 이 파일은 24장본을 만들던 11/30 이전 버전이고, 폐기 수치
# "CNN 채점 비용 59.0초 vs 60.6초"를 그대로 담고 있다
# (정본: 짝지은 4쌍 중앙값 63.5초 vs 62.5초, `skill/02_docking.md`).
# 무엇이 어떻게 바뀌었는지 추적하려고 지운 대신 표시만 한다.
# 보고서 생성 - 분량 축소 버전 8 (최종)
import docx
from docx import Document
from docx.shared import Pt, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os

doc = Document()

style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)

for section in doc.sections:
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

def add_heading(text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.size = Pt(14) if level == 1 else Pt(12)
    return p

def add_para(text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    return p

def add_table_with_caption(caption, headers, rows, source_path=None):
    p = doc.add_paragraph()
    run = p.add_run(caption)
    run.bold = True
    run.font.size = Pt(10)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        for p in hdr_cells[i].paragraphs:
            for run in p.runs:
                run.font.size = Pt(9)
                run.bold = True
    for r, row in enumerate(rows):
        row_cells = table.rows[r + 1].cells
        for c, val in enumerate(row):
            row_cells[c].text = str(val)
            for p in row_cells[c].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
    if source_path:
        p = doc.add_paragraph()
        run = p.add_run(f"(원본: {source_path})")
        run.font.size = Pt(9)
        run.italic = True
    doc.add_paragraph()
    return table

def add_figure(caption, source_path):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(caption)
    run.bold = True
    run.font.size = Pt(10)
    fig_path = os.path.join('C:\\Users\\happi\\deeplearning\\cdk2', source_path)
    if os.path.exists(fig_path):
        try:
            doc.add_picture(fig_path, width=Inches(5.5))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        except:
            pass
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"(원본: {source_path})")
    run.font.size = Pt(9)
    run.italic = True
    doc.add_paragraph()

# ===== 제목 =====
title = doc.add_heading('CDK2 가상 스크리닝 계산 예측 보고서', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('HR+/HER2- 전이성 유방암 · CDK4/6 억제제 획득 내성 표적\n계산 예측 기준 후보 우선순위 설정')
run.font.size = Pt(11)
run.italic = True

p = doc.add_paragraph()
run = p.add_run('산출: 2026-11-23 | 도구: GNINA v1.3.3, Morgan+RF, ADMET-AI 2.0.1, REINVENT4 prior')
run.font.size = Pt(9)
run.italic = True

doc.add_page_break()

# ===== 1. 요약 (상한 600자) =====
add_heading('1. 요약', 1)

add_para('이 보고서는 HR+/HER2- 전이성 유방암에서 CDK4/6 억제제 획득 내성의 기전인 cyclin E1-CDK2 활성화를 표적으로, wild type 사람 CDK2(PDB 3RPR)에 대한 저분자 ATP 경쟁 저해 후보 30개를 계산 예측 기준으로 선별한 과정을 기술한다. 실험 검증은 수행하지 않았다.')

add_para('ChEMBL 37 2,897,819개 화합물에서 5단계 깔따기(물리화학 필터 → ML 활성 예측 → 다양성 선별 → GNINA 도킹 → ADMET 하드 필터)를 거쳐 최종 30개를 도출했다. REINVENT prior sampling으로 기존 집합 밖의 신규 분자 9,609개를 생성하여 탐색 범위를 확장했다.')

add_table_with_caption(
    '표 1. 단계별 통과 분자 수',
    ['단계', '내용', '수'],
    [
        ['1', 'ChEMBL 37 전체', '2,897,819'],
        ['1', '물리화학 필터 통과', '1,423,957'],
        ['2', 'ML 점수 산출', '1,423,956'],
        ['3', '다양성 선별', '1,000'],
        ['4', 'GNINA 도킹 성공', '995'],
        ['5', 'ADMET 통과 = 최종 후보', '30'],
        ['6', 'REINVENT 생성 → 신규', '10,000 → 9,609'],
    ],
    'experiment/00_counts.csv'
)

add_para('결론: CDK4/6 억제제 내성 환경에서 wild type CDK2 저해 후보의 계산 예측 우선순위 30개를 제시했다. 이들은 모두 5단계 하드 필터를 통과한 전부다("상위 30개"가 아니라 통과한 30개 전부).')

# ===== 2. 질환·타겟 선정 (상한 1,400자) =====
add_heading('2. 질환·타겟 선정', 1)

add_para('CDK4/6 억제제 내성 HR+/HER2- 전이성 유방암을 표적 질환으로 좁혔다. CDK4/6 억제제와 내분비 치료는 HR+ 전이성 유방암 표준 치료이나 대부분 환자가 내성을 획득하며, 그 기전이 cyclin E-CDK2 활성화이다(Seriak D et al., J Clin Invest 2026;136(20):e207631, doi:10.1172/JCI207631). 본 프로젝트의 질문은 "유방암"이 아니라 "CDK4/6 억제제에 내성을 획득한 HR+/HER2-" 하위유형이다.')

add_table_with_caption(
    '표 2. 근거 URL (직접 열어 확인할 수 있는 1차 출처)',
    ['근거 종류', 'URL', '2026-11-23 확인'],
    [
        ['타겟-질환 연관 (Open Targets)', 'https://platform.opentargets.org/target/ENSG00000123374', 'HTTP 200'],
        ['연관 근거 상세 (Open Targets)', 'https://platform.opentargets.org/evidence/ENSG00000123374/MONDO_0007254', 'HTTP 200'],
        ['단백질 기능·서열 (UniProt)', 'https://rest.uniprot.org/uniprotkb/P24941.json', 'HTTP 200'],
        ['단백질 구조 (RCSB PDB)', 'https://www.rcsb.org/structure/3RPR', 'HTTP 200'],
        ['활성 데이터 타겟 (ChEMBL)', 'https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL301/', 'HTTP 200'],
        ['질환 맥락 리뷰 (JCI)', 'https://doi.org/10.1172/JCI207631', '자동 조회 503 — 브라우저 확인'],
        ['임상시험 (tegtociclib)', 'https://clinicaltrials.gov/study/NCT04553133', '자동 조회 실패(TLS) — 브라우저 확인'],
    ],
    'experiment/00_target_evidence/'
)

add_para('마지막 2건은 이 컴퓨터에서 자동 조회가 막힌 것이며, URL이 틀렸다는 뜻이 아니다. 원자료는 experiment/00_target_evidence/에 저장했다.')

add_table_with_caption(
    '표 3. Open Targets 후보 타겟 비교 (유방암 MONDO_0007254)',
    ['타겟', '역할', 'Open Targets 점수', '채택 여부'],
    [
        ['CDK6', '세포주기 G1 키나아제', '0.7441', '제외 — 승인 약물 존재, 프로젝트 전제가 그 약물 내성'],
        ['CDK4', '세포주기 G1 키나아제', '0.7325', '제외 — 같은 이유'],
        ['CCNE1', 'cyclin E1', '0.5125', '제외 — 사이클린은 ATP 포켓 없어 도킹 대상 아님'],
        ['CDK2', 'cyclin E1-CDK2 촉매 소단위', '0.1426', '채택'],
        ['CDK1', '세포주기 M기 키나아제', '0.1421', '제외 — 정상 세포 분열 필수, 선택성 확보 어려움'],
    ],
    'experiment/00_target_evidence/refetch.md'
)

add_para('CDK2의 집계 점수(0.1426)는 CDK4/6보다 약 5배 낮다. CDK2 전체 연관 질환 668개 중 유방암은 7위이고 상위는 신경퇴행성 질환이다. 이 낮은 점수가 CDK2가 틀린 표적이라는 뜻은 아니다. Open Targets 점수는 유방암 전체에 대한 문헌·유전학 증거의 집계이고, 이 프로젝트의 질문은 거기서 좁혀진 "CDK4/6 억제제 내성 HR+/HER2-" 하위유형이며, cyclin E1-CDK2 축이 내성 기전으로 수렴한다는 것이 JCI 리뷰의 요지다. 집계 점수가 낮은 것은 승인 약물이 없고 증거가 최근에 쌓이는 단계로 읽는다. CCNE1이 0.5125로 비교적 높은 것이 이 축의 질환 연관성을 뒷받침한다.')

add_para('한계: Open Targets 점수는 하위유형별 내성 맥락을 반영하지 않는다. 이 선정의 직접 근거는 점수가 아니라 JCI 리뷰이고, Open Targets는 교차 확인용으로만 사용했다.')

add_para('승인된 선택적 CDK2 억제제는 아직 없다. 임상 단계 후보: tegtociclib(Pfizer, 1/2a상, NCT04553133), INCB123667(Incyte, 1상, NCT05238922), INX-315(Inyclix Bio, 1/2상, NCT05735080), BG-68501(BeOne, 1a/1b상, NCT06257264), BLU-222(Blueprint, 1/2상 — 개발 중단), AVZO-021·AZD8421·ECI830·NKT3447(1상) 등(출처: Seriak D et al., J Clin Invest 2026).'

add_heading('2.1 단백질 구조 선정', 2)

add_para('사용한 PDB는 3RPR(해상도 1.75Å, 리간드 25Z, chain A 단독)이다. 이 구조는 변이 없는 wild type 사람 CDK2다.')

add_table_with_caption(
    '표 4. 3RPR wild type 근거 (RCSB 원본 PDB 헤더)',
    ['레코드', '내용', '뜻'],
    [
        ['DBREF', 'UNP P24941 CDK2_HUMAN 1 298', 'UniProt P24941(사람 CDK2) 1-298 전체와 대응'],
        ['SOURCE', 'HOMO SAPIENS, TAXID: 9606, GENE: CDK2', '사람 CDK2'],
        ['SEQADV', '8개 전부 EXPRESSION TAG (잔기 -7~0)', 'ENGINEERED MUTATION 0개 — 변이 없음'],
        ['파일 전체', 'mutation 문자열 0회', '점 변이 기재 없음'],
    ],
    'experiment/00_target_evidence/3RPR_wildtype_evidence.txt'
)

add_para('SEQADV 8개는 전부 발현 태그이고, GST 절단 흔적(잔기 -7~0)이다. CDK2 서열 자체(1-298)에는 치환이 없다. 태그 8잔기는 N말단 밖이고 포켓 잔기는 Ile10~Asp145이므로 도킹 박스와 겹치지 않는다. 세 출처(Open Targets·UniProt·3RPR) 교차 대조로 같은 단백질을 가리킴을 확인했다(Open Targets proteinIds에 P24941 존재, UniProt 298잔기 = 3RPR DBREF 1-298).')

add_para('탈락 구조: 6INL(1.75Å)은 결손 구간 148-162가 포켓 잔기 Asp145 직후에 위치해 결합 부위 신뢰도 낮음. 5L2W(2.80Å)는 해상도 부족, cyclin E 동반으로 복잡(B사슬 57-87 결손). 다만 5L2W의 dinaciclib은 임상 화합물이므로 최종 후보와의 비교 대상으로 보관한다. 한계: 이 구조(3RPR)로는 변이 특이적 작용을 판정할 수 없다. CDK2 변이체에 대한 선택성이나 내성 기전 질문은 그 변이 구조를 따로 구해야 답할 수 있다.')

# ===== 3. 데이터 (상한 800자) =====
add_heading('3. 데이터', 1)

add_para('ChEMBL301(CDK2)에서 IC50/Ki/Kd를 수집했다(스크립트: scripts/01_fetch_chembl_cdk2.py). 원본 5,367건에서 정제 후 2,724개 분자 데이터셋을 구축했다.')

add_table_with_caption(
    '표 5. 활성 데이터 정제 단계별 제거',
    ['단계', '제거', '잔여'],
    [
        ['SMILES 누락', '6', '5,361'],
        ['활성값 누락', '58', '5,303'],
        ['nM 외 단위', '52', '5,251'],
        ['부등호(>, <) 데이터', '1,727', '3,524'],
        ['분자 단위 중앙값 통합', '—', '2,724개 분자'],
    ],
    'experiment/01_chembl_cdk2_activity.csv'
)

add_para('최종 데이터셋: 분자 2,724개, 활성(pActivity >= 6.0, IC50 <= 1μM) 1,788개(65.6%), 비활성 936개(34.4%). pActivity 범위 1.80~10.05, 중앙값 6.49(IC50 약 320nM). 세 지표 통합 이유: IC50만으로는 데이터가 부족해서다. 세 지표는 측정 방식이 달라 엄밀히 동일 척도가 아니며, 이로 인한 오차를 감수한 선택이다(부등호 데이터 1,727건, 32%는 정확한 수치가 아니어서 회귀 학습에 부적합해 제외. 다만 확실한 비활성 사례이므로 폐기하지 않고 보관).')

add_para('표준화(염 제거 → 중성화 → 정규 SMILES)와 중복 제거를 분할 전에 수행했다. 2,724개 → 중복 구조 3개 통합 → 2,721개, Murcko scaffold 1,173종.')

add_table_with_caption(
    '표 6. Scaffold split 결과 (scripts/04_scaffold_split.py)',
    ['split', '분자 수', '비율', '활성', '활성 비율', 'scaffold 수', 'pActivity 중앙값'],
    [
        ['train', '2,176', '80.0%', '1,483', '68.2%', '628', '6.56'],
        ['val', '272', '10.0%', '143', '52.6%', '272', '6.02'],
        ['test', '273', '10.0%', '159', '58.2%', '273', '6.13'],
    ],
    'experiment/04_split/'
)

add_para('같은 골격이 두 split에 걸치지 않는다(교집합 전부 0, 검증 완료). val·test는 전부 단일 분자 골격이므로 test의 모든 분자는 처음 보는 골격이다. 무작위 분할을 쓰지 않은 이유: CDK2 억제제는 같은 골격의 유사체가 몰려 있어 무작위로 나누면 test에 train과 거의 같은 분자가 들어가 성능이 부풀려진다. 그 모델로 142만 개를 거르면 실패한다.')

# ===== 4. 파이프라인 개요 (상한 600자) =====
add_heading('4. 파이프라인 개요', 1)

add_para('전체 파이프라인은 5단계 깔따기 + 6단계 탐색 확장으로 구성된다.')

add_table_with_caption(
    '표 7. 단계별 역할',
    ['단계', '입력→출력', '핵심 정보', '도구', '스크립트'],
    [
        ['1. 물리화학 필터', '2,897,819 → 1,423,957', '물리화학적 성질', 'RDKit', '07_physchem_filter.py'],
        ['2. ML 활성 예측', '1,423,956 → 20,000', '구조 유사성(학습 패턴)', 'Morgan+RF', '08_ml_screen.py'],
        ['3. 다양성 선별', '10,000 → 1,000', '구조적 중복 제거', 'sphere exclusion', '09_diversity_select.py'],
        ['4. GNINA 도킹', '996 → 995 → 상위 100', '3D 포켓 상호작용', 'GNINA v1.3.3', '11_dock_1000.ipynb'],
        ['5. ADMET', '100 → 30', '약물 유사성·독성', 'ADMET-AI 2.0.1', '13_admet.py'],
        ['6. REINVENT 생성', '10,000 → 9,609 신규', '집합 밖 신규 분자', 'REINVENT4 LSTM', '15_reinvent_sample.py'],
    ],
    'experiment/00_counts.csv, skill/03_screening.md'
)

add_figure(
    '그림 1. 단계별 통과 분자 수 (로그 축). 3단계 1,000개에서 3D 구조 생성 성공 996개로 감소.',
    'experiment/06_figures/fig6_pipeline_funnel.png'
)

add_para('자원 제약 인지: CNN 채점 비용이 사실상 0(59.0초 vs 60.6초)이고 병목은 CPU 탐색(vCPU 2코어)임을 실측으로 확인했다. 그 결과 도킹 대상을 3,000→1,000개로 축소했다(1,000개면 약 15시간, 3,000개는 약 50시간으로 무료 Colab에서 현실성이 없었다).')

# ===== 5. 활성 예측 모델 비교 (상한 1,600자) =====
add_heading('5. 활성 예측 모델 비교', 1)

add_para('분자를 수에 담는 방식이 서로 다른 세 계열을 같은 scaffold split, 같은 평가 함수로 비교했다(스크립트: scripts/12_chemprop_compare.py, experiment/12_chemprop/). 6개 조합을 평가했다.')

add_table_with_caption(
    '표 8. 모델 6조합 비교 (scaffold split test 273개, 활성 159개)',
    ['모델', '계열', 'PR-AUC', 'ROC-AUC', 'precision', 'recall'],
    [
        ['Morgan + RF', '지문', '0.8807', '0.8231', '0.7403', '0.8428'],
        ['ChemBERTa-10M-MTR + RF', '트랜스포머', '0.8637', '0.7985', '0.7000', '0.8365'],
        ['Chemprop D-MPNN', '그래프', '0.8577', '0.8107', '0.7288', '0.8113'],
        ['ChemBERTa-10M-MTR + LogReg', '트랜스포머', '0.8355', '0.7875', '0.7643', '0.7547'],
        ['ChemBERTa-77M-MLM + RF', '트랜스포머', '0.8262', '0.7446', '0.6309', '0.9245'],
        ['Morgan + LogReg', '지문', '0.7611', '0.7345', '0.7405', '0.7358'],
        ['ChemBERTa-77M-MLM + LogReg', '트랜스포머', '0.7400', '0.6832', '0.6962', '0.6918'],
    ],
    'skill/03_screening.md'
)

add_para('채택: Morgan fingerprint + Random Forest (PR-AUC 0.881). 표현을 학습하는 두 계열(트랜스포머, 그래프)이 모두 고정된 지문에 졌다. 순위가 지문 > 트랜스포머 > 그래프 로 나왔고, 이 순서는 모델 표현력 순서와 반대다. 학습 데이터가 2,721개로 작고 활성 비율이 치우쳐 있으며 화학적으로 몇 개 골격에 몰려 있다. 표현을 데이터에서 배우는 모델은 배울 데이터가 있어야 유리하다.')

add_para('ChemBERTa의 두 사전학습 모델(10M-MTR, 77M-MLM)은 구조가 완전히 동일(hidden 384, layer 3, head 12, vocab 600, 파라미터 3.43M)하다. 다른 것은 사전학습 데이터 규모(1,000만 vs 7,700만)와 목표(multi-task regression vs masked language modeling)뿐이다. 구조가 통제돼 있으므로 성능 차이를 사전학습 목표의 차이로 돌릴 수 있다. 10M-MTR > 77M-MLM — 사전학습 데이터 양보다 학습 목표가 중요했다.')

add_table_with_caption(
    '표 9. ChemBERTa 사전학습 가중치 출처와 무결성',
    ['모델', 'config architectures', 'hidden/layer/head', 'pytorch_model.bin sha256'],
    [
        ['ChemBERTa-10M-MTR', 'RobertaForRegression', '384/3/12', 'f4363d33047eef060388f6b2b1a95ac057bc58c396404c503c2b4fa3eda44d83'],
        ['ChemBERTa-77M-MLM', 'RobertaForMaskedLM', '384/3/12', '95571af26b61ba8d56b9d61ff108b5c9afe96fd69ea3cbd1901d9421e3d2dd6d'],
    ],
    'skill/03_screening.md'
)

add_para('HuggingFace revision 해시를 고정하지 않았다. 대신 실제로 쓴 가중치 파일의 sha256을 적어 두었다. config에 _name_or_path가 없어 원격 revision을 역추적할 수 없다. "revision을 고정했다"고 쓰지 않는다. 대조: 6단계 REINVENT prior는 Zenodo DOI + sha256을 모두 적었다(skill/06_reinvent.md).')

add_para('EF(천장 1.717) 문제: test 활성 비율이 58.2%이므로 EF의 이론적 최대값은 1/0.582 = 1.717이다. 상위를 전부 맞혀도 이 값을 넘지 못하고, 실제로 RF 두 개가 천장에 붙었다(EF 5% = 1.717). 지표가 모델을 구분하지 못하므로 모델 비교는 PR-AUC·ROC-AUC로 했다.')

add_figure(
    '그림 2. 모델 비교: 좌—4계열 PR 곡선, 우—7개 조합 지표와 EF 천장(1.717).',
    'experiment/06_figures/fig2_model_comparison.png'
)

add_para('142만 개에 Morgan+RF를 적용: 상위 20,000개(경계 점수 0.635)를 3단계로 넘겼다. 상위 20,000 내 알려진 CDK2 분자 911개는 후보에서 제외했다(라이브러리가 ChEMBL 전체이므로 학습에 쓴 분자가 그 안에 있다. 신규 후보가 아니다. 순위는 experiment/08_ml_screen/08_known_ranks.csv에 남겼다). 예측 분포: >=0.5 154,536개(10.85%), >=0.7 9,076개(0.64%), >=0.9 920개(0.065%). 계산 시간: 로컬 CPU 8스레드, 60분(초당 약 390개).')

add_para('농축 측정(EF 천장 문제 해결): 스크리닝 모델을 train+val로만 학습했으므로 test 273개는 142만 개 라이브러리 안에 섞여 있는 미지의 분자가 된다. 배경이 커지면서 활성 비율이 0.005% 수준으로 떨어지고, 상위 1% 기준 EF의 이론적 최대값이 100이 된다. 결과: 상위 0.1%(1,424개)에서 test 활성 68개 중 8개 회수, EF 117.6. 상위 1%(14,240개)에서 26개, EF 38.2. 상위 5%(71,198개)에서 39개, EF 11.5. test 활성 분자의 순위 중앙값: 상위 2.07%. Scaffold split이므로 이 68개의 골격은 학습에 전혀 쓰이지 않았다.')

add_figure(
    '그림 3. 좌—142만 개 점수 분포, 우—test 분자 회수 곡선(EF).',
    'experiment/06_figures/fig4_ml_screen.png'
)

add_para('1단계 필터가 알려진 활성 분자를 얼마나 남겼는가: 라벨 데이터 전체 2,721개 중 필터 통과 1,513개(55.6%). 알려진 활성 1,785개 중 필터 통과 987개(55.3%). Lead-like 조건(MW <= 450, 회전결합 <= 7)은 알려진 CDK2 활성 분자의 45%도 떨어뜨린다. 도킹 시간을 줄이기 위해 감수한 손실이며, 그 크기를 실측해 둔 값이다(한계).')

doc.add_page_break()

# ===== 6. 도킹 설정과 검증 (상한 1,600자) =====
add_heading('6. 도킹 설정과 검증', 1)

add_para('GNINA v1.3.3(master:6fe1ce2, Built Jun 30 2026) 사용. Vina 계열 도킹 탐색으로 결합 자세(pose)를 만든 뒤, 3D CNN으로 다시 채점한다. Def2018 입력은 (N, 28, 48, 48, 48) — 28은 원자 종류 등 channel, 48³은 공간 격자. Conv2d가 3×3 = 9개 위치를 보는 반면 Conv3d는 3×3×3 = 27개 위치를 본다. 출력 점수는 minimizedAffinity(Vina 계열, kcal/mol, 음수일수록 유리)와 CNNscore, CNNaffinity(CNN 점수).')

add_table_with_caption(
    '표 10. GNINA 설정',
    ['항목', '값'],
    [
        ['도구', 'GNINA v1.3.3 (master:6fe1ce2)'],
        ['설치', 'GitHub 릴리스 바이너리, Google Drive 저장해 재사용'],
        ['실행 환경', 'Google Colab 무료, Tesla T4 GPU, vCPU 2코어'],
        ['설정', 'exhaustiveness 8, num_modes 9, seed 1, CNN rescore 켬'],
    ],
    'skill/02_docking.md'
)

add_para('속도 실측(실험: experiment/02_gnina_speed/02_gnina_timing.csv, 11/13 재실행본): 리간드 20개(중원자 17~31개). A(CNN 켬) 20개(첫 실행 제외 19개 기준 중앙값 60.0초, 평균 62.1초), B(CNN 끔) 5개로 개수가 다르므로 각자의 중앙값을 비교하면 안 된다. 같은 분자 4쌍으로 비교하니 중앙값 63.5 vs 62.5초로 1초 차이에 불과하다(부호도 엇갈림). 결론: CNN 채점의 추가 비용이 사실상 0이다. 병목은 CNN이 아니라 CPU에서 수행되는 도킹 탐색(Monte Carlo)이며, 무료 Colab은 vCPU가 2코어뿐이라 GPU 성능과 무관하게 여기서 제한된다. 이 실측으로 도킹 대상을 3,000→1,000개로 축소했다.')

add_para('물리화학 필터에 lead-like 조건(회전결합 <= 7, MW <= 450)을 넣었다. "도킹 시간이 분자 크기에 비례한다"를 가정이 아니라 실측으로 확인했다: 회전결합 수 Spearman ρ = 0.875(1개당 +9.9초, R² 0.752), 중원자 수 ρ = 0.945(1개당 +6.7초, R² 0.806). 가장 작은 분자(중원자 17, 회전결합 1)가 19.4초, 가장 큰 분자(중원자 31, 회전결합 9)가 137.7초로 7배 차이가 난다. Lead-like 조건은 이 꼬리를 잘라 평균 도킹 시간을 낮춘다.')

add_para('Redocking 검증: 결정 구조에서 리간드 25Z를 떼어낸 뒤 같은 자리에 다시 도킹해, 원래의 결합 자세를 재현하는지 확인했다.')

add_table_with_caption(
    '표 11. Redocking 검증 결과',
    ['검증', '입력', 'top-pose RMSD', '9개 pose 중 최소', '판정'],
    [
        ['A', '결정 좌표 그대로 입력', '0.60 Å', '0.60 Å', '합격'],
        ['B', 'SMILES에서 3D 새로 생성해 입력', '0.56 Å', '0.56 Å', '합격'],
    ],
    'skill/02_docking.md'
)

add_para('판정 기준 2.0Å. 두 방식 모두 크게 밑돈다. 25Z 도킹 점수 −9.94 kcal/mol, CNNscore 0.993. B를 추가한 이유: A만으로는 "출발 구조를 알려줬으니 맞힌 것 아니냐"는 반론이 가능하다. B는 SMILES에서 ETKDG로 3D 구조를 새로 만들어 넣어 결정 좌표 정보를 완전히 지운다. 그럼에도 0.56Å로 재현했으므로 도킹 설정의 타당성 근거가 더 강하다. RMSD 계산: rdMolAlign.CalcRMS 사용. 대칭을 고려하되 두 분자를 정렬하지 않고 제자리에서 계산한다.')

add_figure(
    '그림 4. Redocking: 결정 구조 25Z(녹색)와 도킹 예측 자세(굴색) 중첩. A/B 모두 2.0Å 기준 크게 밑돈다.',
    'experiment/06_figures/fig1_redocking.png'
)

add_para('박스 크기 점검 — 추정 기각 사례: 속도 측정 20개 중 CHEMBL271182 하나가 Vina +1.10 kcal/mol로 나왔다(양수 = 결합 불성립). 처음에는 박스를 벗어난 것으로 추정하고 세 가지 박스로 다시 도킹해 확인했다. 16Å(현행) −8.80 / 20Å −8.93 / 24Å −8.91로, 같은 16Å 박스에서 음수가 나왔고 세 박스 차이는 0.13 kcal/mol에 불과하다. → 박스 크기는 원인이 아니었다. 박스는 현행대로 유지한다.')

add_para('진짜 원인 — 리간드 3D 구조 생성: 속도 측정 노트북의 리간드 준비 코드에 두 가지 결함. (1) 난수 시드를 고정하지 않았다. ETKDGv3() 기본값은 매번 다른 구조. (2) MMFF 최적화 기본 200회, 수렴 확인 없음(수렴 실패 시 1 반환하는데 버림). 뒤틀린 구조가 단백질과 충돌해 양수 점수가 된 것이다. 고친 코드로 재실행 확인(11/13): 같은 분자, 같은 박스, 같은 도킹 설정이고 리간드 3D 구조 생성 코드만 달라졌다. CHEMBL271182 Vina가 +1.10 → −8.56으로 바뀌었고, 20개 중 양수 점수가 1개 → 0개가 됐다. 점수 범위도 −9.92 ~ +1.10 → −9.92 ~ −6.00으로 개선됐다. 양수 점수가 사라졌으므로 진단이 맞았다는 것이 확인된다. 이 과정 자체가 추정→실측 기각→원인 확인의 서술 대상이다. 본 도킹에서는 시드를 고정하고 최적화 반복을 늘리며 수렴을 확인하도록 수정했다.')

add_para('본 도킹 실행 결과(2026-11-13~11-22 완료):')

add_table_with_caption(
    '표 12. 본 도킹 결과',
    ['항목', '값'],
    [
        ['도킹 입력 / 성공 / 실패', '996 / 995 / 1 (C0122, CHEMBL3604468, 포즈 0개)'],
        ['총 소요 / 1개당 중앙값', '21.7시간 / 77.8초'],
        ['Vina 점수 중앙값 (최저)', '−8.657 (−11.155)'],
        ['CNNaffinity 중앙값 (최고)', '7.149 (8.236)'],
    ],
    'experiment/11_docking/11_docking_results.csv'
)

add_para('소요 시간 추정이 맞았다. 11/13에 회전결합 수 회귀로 19~22시간을 추정했다. 실측 21.7시간으로 그 범위 안에 들어왔다.')

add_para('두 점수는 서로 다른 순위를 준다 — Spearman ρ = −0.431. Vina는 낮을수록, CNNaffinity는 높을수록 유리하므로 부호가 음수인 것이 일치 방향이다. 절댓값 0.431은 두 점수가 상당히 다른 순위를 매긴다는 뜻이다. 상위 100개를 두 점수의 순위 평균으로 고른 설계가 결과적으로 타당했다(설계는 결과를 보기 전에 정했다). 4단계는 2단계가 주지 않는 정보를 준다 — Spearman ρ = −0.114. 2단계 RF 예측 확률과 4단계 Vina 점수의 순위 상관이 −0.114로 거의 무상관이다.')

add_para('CNN rescore 한계 실측치: vina_top이 양수인 분자가 9개(0.9%) 있다(최대 +36.79). 그런데 같은 분자의 vina_best는 9개 전부 음수(−7.6~−9.9)다. 괜찮은 포즈가 있었는데 CNN이 그것이 아닌 포즈를 1위로 올린 경우다. 두 값을 모두 기록하기로 한 결정이 옳았다는 근거다.')

add_figure(
    '그림 5. 도킹 점수 분포 및 상관. (a) Vina 분포, (b) Vina vs CNNaffinity + Spearman ρ, (c) 2단계 ML vs Vina ρ = −0.114.',
    'experiment/06_figures/fig8_docking_scores.png'
)

add_para('표현 주의: 도킹 점수는 실험으로 검증된 결합 친화도가 아니다. 새 후보에 대해서는 순위만 산출한다. "hit"이라는 표현을 쓰지 않는다. Redocking이 통과했다는 것은 도킹 설정이 알려진 결합 자세를 재현했다는 뜻이지, 새 화합물의 결합을 보장한다는 뜻이 아니다.')

doc.add_page_break()

# ===== 7. 스크리닝 결과 (상한 1,400자) =====
add_heading('7. 스크리닝 결과', 1)

add_para('142만 개에 Morgan+RF를 적용했다. 상위 20,000개 중 알려진 CDK2 분자 911개를 제외한 19,089개가 남았다. 이 중 점수 상위 10,000개를 3단계로 넘겼다(경계 점수 0.635).')

add_table_with_caption(
    '표 13. 2단계 결과',
    ['항목', '값'],
    [
        ['입력', '1,423,956'],
        ['상위 20,000개 (경계 점수 0.635)', '20,000'],
        ['상위 20,000 내 알려진 CDK2 분자 (제외)', '911'],
        ['3단계 전달 (점수 상위 10,000)', '10,000'],
        ['계산 시간', '로컬 CPU 8스레드, 60분 (초당 약 390개)'],
    ],
    'experiment/08_ml_screen/08_screen_stats.json'
)

add_para('3단계 다양성 선별: 점수 상위 10,000개에서, 이미 고른 분자와 Tanimoto 0.6 이상으로 겹치지 않는 분자를 점수 높은 순서로 1,000개 골랐다(sphere exclusion). 유사제로 제외된 분자는 2,556개다.')

add_table_with_caption(
    '표 14. 다양성 선별 방식 비교',
    ['항목', '다양성 선별 1,000개', '점수 상위 1,000개 (비교용)'],
    [
        ['서로 다른 Murcko 골격 수', '775', '426'],
        ['집합 내 최근접 유사도 평균', '0.526', '0.788'],
    ],
    'experiment/09_diversity/09_selection_stats.json'
)

add_para('점수만 보고 1,000개를 뽑으면 골격이 426종으로 줄어든다. 같은 도킹 시간(약 16시간)으로 1.8배 넓은 화학 공간을 보기 위한 선택이다. 선택된 분자의 RF 점수는 0.760~1.000이고, ML 순위로는 4,363위까지 내려갔다. 점수를 일부 포기하고 구조적 다양성을 얻은 것이다. 평균 분자량 383.3, 평균 logP 2.96, 평균 회전결합 4.83개, 평균 중원자 27.0개. Butina가 아닌 이유: Butina는 클러스터 중심 분자를 뽑는데, 중심은 점수와 무관하게 결정되므로 클러스터 안에서 가장 유망한 분자를 놓칠 수 있다. Sphere exclusion은 점수 우선순위를 유지한 채 유사 구조만 배제한다. 10,000×10,000 거리 행렬(5천만 쌍)을 만들지 않아 메모리도 적게 쓰고, 난수를 쓰지 않아 결과가 항상 같다.')

add_figure(
    '그림 6. 좌—선별 방식별 구조 중복(골격 수), 우—도킹 대상의 물성 분포.',
    'experiment/06_figures/fig5_diversity.png'
)

add_para('리간드 3D 구조 생성(scripts/10_ligand_prep.py → experiment/10_ligands/): 1,000개 중 996개 생성 성공(MMFF 힘장 없음 3개, conformer 생성 실패 1개). ETKDGv3, randomSeed = 42 — 같은 입력이면 항상 같은 좌표. MMFF94s, maxIters = 2000, 수렴 코드 확인. 수소를 뗀 SDF — 3단계 redocking B(RMSD 0.56Å)와 같은 입력 형식.')

add_para('이 단계를 따로 둔 이유: 2단계에서 Vina 점수가 +1.10 kcal/mol(결합 불성립)인 분자가 나왔기 때문이다. 박스가 작아서라고 추정했으나 16/20/24Å 비교에서 차이가 0.13 kcal/mol뿐이라 기각됐고, 실제 원인은 시드를 고정하지 않은 ETKDG와 수렴을 확인하지 않은 MMFF 최적화, 즉 3D 구조 생성 품질이었다. 도킹 입력 996개 중 3D 생성 실패 4개는 도킹 단계로 가지 못했다.')

doc.add_page_break()

# ===== 8. 최종 후보 구조 (상한 1,400자) =====
add_heading('8. 최종 후보 구조', 1)

add_para('4단계 도킹 상위 100개에 5단계 ADMET 하드 필터를 적용한 결과 30개가 통과했다. 최종 후보는 상위 30개를 고른 것이 아니라, 하드 필터를 통과한 30개 전부다(스크립트의 N_FINAL = 30과 통과 개수가 우연히 같은 값이 됐다).')

add_table_with_caption(
    '표 15. ADMET 하드 필터 결과 (입력 100개)',
    ['항목', '수'],
    [
        ['입력 (4단계 도킹 상위 100개)', '100'],
        ['hERG 저해 (심장 독성) 백분위 > 90 탈락', '15'],
        ['AMES 돌연변이성 (유전독성) 백분위 > 90 탈락', '5'],
        ['DILI (약물 유발 간손상) 백분위 > 90 탈락', '58'],
        ['하드 필터 통과 (중복 위반 1회 집계)', '30'],
        ['최종 후보', '30'],
        ['탈락 합계 (중복 1회 집계)', '70'],
    ],
    'experiment/13_admet/13_admet_summary.md'
)

add_para('실질적으로 DILI 단일 지표가 깔따기를 지배했다(탈락 70개 중 DILI 58개, hERG 15, AMES 5). 세 지표를 병렬로 적용한 설계였지만 결과적으로는 거의 DILI 필터 하나로 작동했다.')

add_para('판정 기준(도킹 결과 보기 전에 확정): 독성 관련 예측값이 승인 약물 2,845개 분포의 상위 10% 안(백분위 > 90)이면 탈락시킨다. 처음에는 p > 0.5를 탈락 기준으로 적어 두었다. 그런데 승인 약물 2,845개에 같은 기준을 대 보니 DILI 44.3%, hERG 37.2%, AMES 20.9%가 p > 0.5였다. 0.5로 자르면 이미 시판 중인 약의 44%가 간독성으로 탈락한다. 즉 0.5는 이 모델들의 출력 분포에서 "안전/위험"을 가르는 값이 아니다. 그래서 기준을 외부 기준점(승인 약물 분포)에 맡기는 방식으로 바꿨다. 변경 근거가 우리 분자의 결과가 아니라는 점이 중요하다(판단 근거는 승인 약물 2,845개의 분포이고, 이 자료는 이 프로젝트와 무관하게 패키지에 들어 있다).')

add_para('문턱 민감도(백분위 80/90/95에서 통과 2/30/56, 15배 차이): 기준이 견고하다는 증거가 아니라 민감하다는 증거다. 백분위 90은 결과를 보기 전에 정했고 보고 나서 바꾸지 않았지만, "30개"라는 수 자체에 의미를 두지 않기로 했다.')

add_para('최종 후보 30개 — 도킹 점수는 kcal/mol 단위이며 실험 결합 친화도가 아니다. ML 점수는 0~1 확률이며 활성을 예측한 값이 아니라 유사성 기반 순위 도구다.')

add_table_with_caption(
    '표 16. 최종 후보 30개 (상위 30개가 아니라 하드 필터 통과 전부)',
    ['순위', 'dock_id', 'chembl_id', 'ML 점수', 'vina_top', 'CNNaffinity', 'QED', 'MW', 'logP'],
    [
        ['1', 'C0132', 'CHEMBL4864763', '0.8907', '−11.01', '8.02', '0.421', '396.9', '4.87'],
        ['2', 'C0714', 'CHEMBL5921846', '0.7802', '−10.19', '8.06', '0.530', '449.6', '2.30'],
        ['3', 'C0564', 'CHEMBL6191011', '0.7980', '−10.03', '8.02', '0.737', '441.5', '2.08'],
        ['4', 'C0526', 'CHEMBL3657549', '0.8030', '−10.03', '8.01', '0.495', '441.9', '3.18'],
        ['5', 'C0835', 'CHEMBL4744889', '0.7710', '−9.76', '8.11', '0.648', '410.5', '3.46'],
        ['6', 'C0506', 'CHEMBL3237167', '0.8052', '−9.73', '8.07', '0.444', '443.5', '1.39'],
        ['7', 'C0778', 'CHEMBL5428033', '0.7746', '−10.05', '7.70', '0.658', '449.5', '3.22'],
        ['8', 'C0960', 'CHEMBL6190184', '0.7620', '−9.91', '7.75', '0.715', '437.5', '2.64'],
        ['9', 'C0187', 'CHEMBL1271330', '0.8680', '−10.05', '7.66', '0.676', '417.5', '2.18'],
        ['10', 'C0759', 'CHEMBL5438574', '0.7760', '−10.12', '7.64', '0.700', '402.5', '3.02'],
        ['11', 'C0803', 'CHEMBL6190796', '0.7730', '−10.32', '7.61', '0.683', '406.5', '3.93'],
        ['12', 'C0052', 'CHEMBL2006674', '0.9287', '−9.65', '7.92', '0.470', '396.5', '2.28'],
        ['13', 'C0262', 'CHEMBL3735231', '0.8493', '−10.10', '7.61', '0.525', '438.5', '4.52'],
        ['14', 'C0913', 'CHEMBL5308064', '0.7656', '−9.97', '7.64', '0.604', '403.4', '3.56'],
        ['15', 'C0366', 'CHEMBL4104057', '0.8260', '−9.48', '8.14', '0.369', '434.5', '2.82'],
        ['16', 'C0979', 'CHEMBL5989114', '0.7613', '−10.12', '7.57', '0.511', '408.4', '3.54'],
        ['17', 'C0309', 'CHEMBL5883263', '0.8355', '−9.51', '7.90', '0.738', '430.5', '4.60'],
        ['18', 'C0519', 'CHEMBL2071208', '0.8039', '−9.47', '8.02', '0.487', '437.4', '1.68'],
        ['19', 'C0059', 'CHEMBL2158856', '0.9260', '−10.04', '7.59', '0.634', '425.5', '1.68'],
        ['20', 'C0826', 'CHEMBL5079800', '0.7717', '−9.46', '8.04', '0.483', '432.5', '3.44'],
        ['21', 'C0504', 'CHEMBL2071205', '0.8054', '−9.45', '8.09', '0.682', '423.4', '2.92'],
        ['22', 'C0568', 'CHEMBL6188429', '0.7977', '−10.44', '7.46', '0.541', '421.5', '4.23'],
        ['23', 'C0551', 'CHEMBL6023268', '0.7992', '−9.48', '7.74', '0.800', '401.9', '2.67'],
        ['24', 'C0585', 'CHEMBL488446', '0.7951', '−10.27', '7.46', '0.606', '420.4', '2.81'],
        ['25', 'C0082', 'CHEMBL5839886', '0.9125', '−10.30', '7.43', '0.703', '384.4', '3.28'],
        ['26', 'C0279', 'CHEMBL5433221', '0.8434', '−9.43', '7.68', '0.580', '433.4', '3.17'],
        ['27', 'C0615', 'CHEMBL5565202', '0.7915', '−11.00', '7.40', '0.483', '447.5', '4.51'],
        ['28', 'C0111', 'CHEMBL6020087', '0.8988', '−10.68', '7.37', '0.547', '440.5', '3.65'],
        ['29', 'C0277', 'CHEMBL1270818', '0.8440', '−10.24', '7.39', '0.766', '404.5', '0.52'],
        ['30', 'C0426', 'CHEMBL4762845', '0.8160', '−9.64', '7.49', '0.638', '404.4', '4.35'],
    ],
    'experiment/13_admet/13_final_candidates.csv'
)

add_para('열 설명: ML 점수(Morgan+RF CDK2 활성 확률 0~1, 높을수록 활성 유사), vina_top(pose 1의 Vina 점수 kcal/mol, 음수일수록 유리), CNNaffinity(CNN이 매긴 점수, 양수 높을수록 유리), QED(정량적 약물 유사도 0~1), MW(분자량), logP(옥탄올/물 분배계수). 주의: vina_top과 vina_best를 혼동하지 않는다. CNN rescore를 켜면 gnina가 pose를 CNNscore 순으로 정렬하므로, pose 1의 Vina 점수(vina_top)는 Vina 기준 최선값이 아니다. vina_best는 전체 pose 중 최소다.')

add_figure(
    '그림 7. 최종 후보 30개 구조. 각 분자의 2D 구조와 핵심 물리화학적 지표를 함께 표시한다.',
    'experiment/06_figures/fig10_candidates.png'
)

add_para('포켓 상호작용과 기존 억제제 비교: 최종 후보 30개의 도킹 점수는 −11.01 ~ −9.43 kcal/mol(vina_top) 범위다. C0132(vina_top −11.01)가 가장 낮다. 이 값은 redocking에서 얻은 25Z의 −9.94보다 낮은(더 유리한) 점수이나, 실험 결합 친화도가 아니며 두 값의 직접 비교는 동일한 설정과 리간드 준비 조건에서만 유효하다. 5L2W의 dinaciclib은 임상 화합물이므로 최종 후보와의 비교 대상으로 보관한다.')

add_para('후보별 제외 이유는 experiment/07_filter/07_filter_audit_labeled.csv에 있다(라벨 데이터 2,724개 중 통과 1,528 / 탈락 1,196 — lead-like 948, PAINS 146, Lipinski 94, 크기 8). 142만 전체의 분자별 감사는 저장하지 않았다는 한계를 함께 적는다.')

add_figure(
    '그림 8. ADMET 단계별 탈락 funnel. (a) 항목별 탈락 수, (b) 백분위 문턱 민감도.',
    'experiment/06_figures/fig9_admet_funnel.png'
)

doc.add_page_break()

# ===== 9. 탐색 범위 확장 (상한 1,000자) =====
add_heading('9. 탐색 범위 확장', 1)

add_para('탐색 범위를 넓힌 두 방법이 있다(과제 명세 필수 포함 4번).')

add_para('첫째, 3단계 sphere exclusion 다양성 선별 — 기존 집합 안에서 범위를 넓혔다. 1~3단계는 ChEMBL 290만 개라는 이미 존재하는 집합 안에서 추렸다. 깔따기가 좁히기만 하므로, 그 집합에 없는 구조는 끝까지 나오지 않는다. 점수 상위 10,000개에서 Tanimoto 0.6 이상으로 겹치지 않는 분자를 점수 높은 순서로 1,000개 골랐다. 결과: 서로 다른 Murcko 골격 775종(점수 상위 1,000개로 뽑으면 426종), 집합 내 최근접 유사도 평균 0.526(점수 상위 1,000개는 0.788). 같은 도킹 시간(약 16시간)으로 1.8배 넓은 화학 공간을 본 셈이다.')

add_para('둘째, 6단계 REINVENT 생성 — 집합 밖에 분자를 만들었다. REINVENT는 SMILES를 token 열로 보고 다음 token을 예측하는 LSTM이라, 학습 분포에서 새 SMILES를 만들어 낸다. 탐색 범위를 넓히는 방향이 반대다. 모델 계열도 하나 늘어난다. 2단계에서 비교한 것은 지문(Morgan)·트랜스포머(ChemBERTa)·그래프(Chemprop D-MPNN) 세 계열이었고, 여기에 순환신경망(LSTM)이 더해져 4계열이 된다.')

add_table_with_caption(
    '표 17. REINVENT prior 정보',
    ['항목', '값'],
    [
        ['출처', 'Zenodo 10.5281/zenodo.15641297 (REINVENT4 priors), 23.2 MB'],
        ['sha256', 'b6513ec6dbc54c87ea45cdbf9b4aaefadd7652548b74175366b27f12ec5732fe'],
        ['사전학습 데이터', 'ChEMBL 25'],
        ['구조', 'Embedding 256 → LSTM 3층 × 512 → Linear (파라미터 5,805,602)'],
    ],
    'skill/06_reinvent.md'
)

add_para('재학습은 하지 않는다. 가중치를 불러와 sampling만 한다. REINVENT4 패키지를 설치하지 않았다(추가 설치 0개). chemprop-env를 그대로 쓰고, 체크포인트는 제한 Unpickler로 읽고 텐서는 zip 안 storage에서 torch.frombuffer로 직접 만든다. load_state_dict(strict=True)가 "All keys matched successfully"로 통과해 구조 추정이 맞았음을 확인했다.')

add_para('생성 설정: 생성 10,000개, temperature 1.0, seed 20261117, 최대 길이 256 token. 판정 기준(유효율 >= 85%, 중복은 canonical SMILES 정확 일치로만 제거, 필터와 ML은 1·2단계 코드를 기준 변경 없이 그대로 사용, 도킹 후보 50개)은 모두 결과를 보기 전에 정해 적었다.')

add_table_with_caption(
    '표 18. REINVENT 생성 깔따기 (2026-11-17, 로컬 CPU)',
    ['단계', '개수', '비율'],
    [
        ['생성', '10,000', '—'],
        ['RDKit 유효', '9,852', '98.52% (기준 >= 85% 통과)'],
        ['생성 내부 고유', '9,851', '99.99%'],
        ['신규 (정확 일치 없음)', '9,609', '97.54%'],
    ],
    'experiment/15_reinvent/15_stats.json'
)

add_para('정확 일치 제거: 도킹 996개 0, CDK2 활성 데이터 0, 142만 라이브러리 242(2.46%). 142만 라이브러리와 242개가 정확히 일치한 것은 prior가 ChEMBL 25로 학습했고 라이브러리도 ChEMBL에서 받았으므로, 생성 분자의 일부는 새로 만든 것이 아니라 학습 분자를 그대로 재생성한 것이다.')

add_para('이 단계의 가장 중요한 결과: 생성 분자의 ML 점수가 기존 후보보다 확실히 낮다.')

add_table_with_caption(
    '표 19. ML 점수 비교 (중앙값)',
    ['집합', 'n', '중앙값'],
    [
        ['생성 분자 (필터 통과)', '5,581', '0.342'],
        ['3단계 선별 (2단계 상위)', '1,000', '0.806'],
    ],
    'experiment/15_reinvent/ml/08_screen_stats.json'
)

add_para('3단계 선별 1,000개의 최저 점수는 0.7600인데, 생성 분자 5,581개 중 그 점수에 도달한 것은 1개(0.02%)다. 생성 분자의 ML 점수 중앙값(0.342)이 3단계 선별 1,000개(0.806)보다 낮다. 예상한 결과이고, 숨길 결과가 아니다. Prior는 ChEMBL 전체로 사전학습했을 뿐 CDK2를 모르므로 표적 특이성이 없다. 생성이 탐색 범위를 넓히는 것은 맞지만, 넓힌 영역의 평균 품질은 기존 집합의 상위권보다 낮다. 깔따기를 ChEMBL에서 시작한 선택이 틀리지 않았다는 근거이기도 하다.')

add_para('생성 분자 50개 도킹(2026-11-23, Colab T4): G001~G050, 48개 성공, 2개 실패(G010, G037). 4단계와 같은 GNINA 설정·같은 박스로 돌려 점수를 직접 비교했다(3,558초, 약 1시간).')

add_table_with_caption(
    '표 20. 생성 분자 도킹 결과 비교 (vina_top, kcal/mol)',
    ['통계량', 'ChEMBL 995', '생성 48'],
    [
        ['최저(최고점)', '−11.15', '−10.92'],
        ['중앙값', '−8.66', '−8.20'],
    ],
    'experiment/17_docking_generated/18_comparison.json'
)

add_para('중앙값은 0.46 kcal/mol 낮다(나쁘다). 예상대로다. 그런데 생성 최고점 −10.92는 ChEMBL 995개의 상위 0.5%에 든다. ChEMBL vina_top 상위 100번째 값은 −9.775이고, 이보다 좋은 생성 분자가 3개 있다. 즉 생성 집합 전체는 ChEMBL보다 못하지만, 상위 몇 개는 ChEMBL 상위권과 겹친다. 생성 분자는 최종 후보에 넣지 않는다. ADMET 하드 필터를 통과한 집합이 아니고(5단계를 돌리지 않았다), 합성 가능성을 검증하지 않았다.')

add_figure(
    '그림 9. REINVENT 생성 분자의 화학 공간. (a) t-SNE 투영, (b) ML 점수 분포, (c) 최근접 Tanimoto 분포.',
    'experiment/06_figures/fig11_reinvent_space.png'
)

add_para('1단계 필터와 2단계 모델을 기준을 바꾸지 않고 그대로 재사용해 비교 가능하게 한 것: 생성 분자에 1단계와 같은 07_physchem_filter.py, 2단계와 같은 08_ml_screen.py를 그대로 적용했다(재학습·재튜닝 없음). 이로써 ChEMBL에서 추린 후보와 생성 후보를 동일 기준으로 비교할 수 있다.')

doc.add_page_break()

# ===== 10. 한계와 재현성 (상한 900자) =====
add_heading('10. 한계와 재현성', 1)

add_para('1. 실험 검증 미수행: 이 프로젝트는 계산 예측이다. 도킹 점수·ML 점수·ADMET 예측값은 모두 계산값이고 실험으로 측정한 결합 친화도·활성·약물동태·독성 자료가 아니다. 최종 후보 30개는 "계산 예측 기준으로 우선순위를 매긴" 결과이며, 실험적 hit이 아니다.')

add_para('2. 사전학습 데이터 및 가중치 출처: ChemBERTa, REINVENT prior, ADMET-AI 모두 사전학습 데이터에 우리 평가 분자가 들어 있는지 확인할 수 없다. ChemBERTa는 HuggingFace revision을 고정하지 않았다. 대신 실제로 쓴 가중치 파일의 sha256을 적어 두었다(10M-MTR: f4363d33…, 77M-MLM: 95571af2…). "revision을 고정했다"고 쓰지 않는다. REINVENT prior는 Zenodo DOI(10.5281/zenodo.15641297) + sha256(b6513ec6…)을 모두 적어 동일 수준의 출처 기록이 가능하다.')

add_para('3. 분자별 감사 미보관: 07_physchem_filter.py는 통과 분자만 저장하고 탈락 분자의 사유는 집계만 하고 버린다. 2,897,819행 전부에 대한 분자별 감사 파일은 저장하지 않았다(되돌려 받으려면 전체를 다시 돌려야 한다). 라벨 데이터 2,724개에 대해서만 분자별 판정을 남겼다(experiment/07_filter/07_filter_audit_labeled.csv, 통과 1,528 / 탈락 1,196 — lead-like 948, PAINS 146, Lipinski 94, 크기 8). 1,528과 1,513의 차이 내역: 활성 데이터 행 2,724 → scaffold split 대상 2,721(동일 구조 3개 병합) → 기준 통과 1,525(병합 3개 전부 통과) → 점수 라이브러리 존재 1,513(12개가 같은 구조로 다른 ChEMBL ID에 대표돼 중복 제거). 미설명 0개.')

add_para('4. 3D 구조 의존성 및 생물학적 한계: ETKDG는 시드를 고정해도 RDKit 버전이 다르면 좌표가 달라질 수 있다. 그래서 도킹 입력 SDF를 저장소에 커밋했다. 3RPR은 wild type이므로 CDK2 변이체에 대한 선택성이나 내성 기전 질문은 그 변이 구조를 따로 구해야 답할 수 있다.')

add_para('5. ADMET 민감도 및 DILI 지배: 백분위 80/90/95에서 통과가 2/30/56으로 15배까지 변한다. 견고하다는 증거가 아니라 민감하다는 증거다. 실질적으로 DILI 단일 지표가 깔따기를 지배했다(탈락 70개 중 58개). 원인은 추정만 가능해서 쓰지 않는다. 양성 도킹 점수(vina_top 양수 9개, 0.9%): CNN rescore가 물리적으로 충돌하는 포즈를 1위로 올린 경우다. 같은 분자의 vina_best는 전부 음수다.')

add_para('6. 기타 한계: 세 지표 통합의 척도 불일치(IC50·Ki·Kd는 측정 방식이 달라 엄밀히 동일 척도가 아니다). 1단계 필터의 알려진 활성 손실(lead-like 조건은 알려진 CDK2 활성 분자의 45%도 떨어뜨린다).')

add_para('재현성 장치:')

add_para('난수 시드 고정: ETKDGv3 randomSeed=42, RF random_state=42, GNINA seed 1, REINVENT sampling seed 20261117.')

add_para('Scarfold split과 누출 방지: 같은 골격이 두 split에 걸치지 않는다(교집합 전부 0). val·test는 전부 단일 분자 골격이므로 test의 모든 분자는 처음 보는 골격이다. Scaler는 train에서만 fit했다.')

add_para('스크립트·결과 파일 경로 명시: 각 단계의 스크립트와 출력 파일을 문서에 명시했다. 예시: scripts/01_fetch_chembl_cdk2.py, scripts/08_ml_screen.py, scripts/13_admet.py, experiment/00_counts.csv, experiment/11_docking/11_docking_results.csv, experiment/13_admet/13_final_candidates.csv. 도킹 입력 SDF를 저장소에 커밋해 고정했다.')

add_para('검증 우선: 생성 분자 도킹 비교 전에 조건 검증을 먼저 했다(scripts/18_compare_generated_docking.py — num_modes 두 집합 모두 9, dock_id 충돌 0건, G001~G050 전부 존재, 어긋나면 종료 코드 1로 중단). Spearman 직접 구현 교차 검증: scipy 없이 직접 구현한 Vina vs CNNaffinity ρ = −0.386이 Colab 노트북이 독립적으로 계산한 값과 일치했다.')

doc.add_page_break()

# ===== 11. 참고문헌 (상한 250자) =====
add_heading('11. 참고문헌', 1)

add_para('이 보고서에 인용한 외부 문헌은 skill/01_data.md에 적힌 것만 사용한다.')

add_table_with_caption(
    '표 21. 참고문헌',
    ['#', '문헌', '출처'],
    [
        ['1', 'Seriak D, Kim JY, Shapiro GI, Giordano A. "Next-generation CDK inhibitors in HR+/HER2- breast cancer." J Clin Invest. 2026;136(20):e207631.', 'doi:10.1172/JCI207631'],
        ['2', 'Swanson K, et al. "ADMET-AI: A machine learning ADMET platform for evaluation of large-scale chemical libraries." Bioinformatics. 2024.', 'doi:10.1093/bioinformatics/btae416'],
        ['3', 'Open Targets Platform — ENSG00000123374 (CDK2)', 'https://platform.opentargets.org/target/ENSG00000123374'],
        ['4', 'UniProt — P24941 (CDK2_HUMAN)', 'https://rest.uniprot.org/uniprotkb/P24941.json'],
        ['5', 'RCSB PDB — 3RPR', 'https://www.rcsb.org/structure/3RPR'],
        ['6', 'ChEMBL — CHEMBL301 (CDK2)', 'https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL301/'],
    ],
    'skill/01_data.md 근거 URL 표'
)

# 저장
output_path = 'C:\\Users\\happi\\deeplearning\\cdk2\\report\\final.docx'
os.makedirs('C:\\Users\\happi\\deeplearning\\cdk2\\report', exist_ok=True)
doc.save(output_path)
print(f'저장 완료: {output_path}')
print(f'단락 수: {len(doc.paragraphs)}')
print(f'표 수: {len(doc.tables)}')
print(f'그림 수: {len(doc.inline_shapes)}')
