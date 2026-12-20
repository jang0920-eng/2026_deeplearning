# 데이터 준비

## 타겟·구조 한 줄 요약

> HR+/HER2− 전이성 유방암 · **CDK4/6 억제제 획득 내성** › **CDK2** (cyclin E1–CDK2
> 복합체의 촉매 소단위, G1/S 전이) › **저해** › Open Targets ENSG00000123374 ·
> UniProt P24941 · JCI 리뷰 doi:10.1172/JCI207631 › **PDB 3RPR** (wild type)

## 근거 URL

AI 답변은 출처가 아니라 검색 단서다. 아래는 직접 열어 확인할 수 있는 1차 출처이고,
응답 원자료는 `experiment/00_target_evidence/` 에 그대로 저장했다 (수집 2026-11-23).

| 근거 종류 | URL | 2026-11-23 확인 |
|---|---|---|
| 타겟–질환 연관 (Open Targets) | https://platform.opentargets.org/target/ENSG00000123374 | HTTP 200 |
| 연관 근거 상세 (Open Targets) | https://platform.opentargets.org/evidence/ENSG00000123374/MONDO_0007254 | HTTP 200 |
| 단백질 기능·서열 (UniProt) | https://rest.uniprot.org/uniprotkb/P24941.json | HTTP 200 |
| 단백질 구조 (RCSB PDB) | https://www.rcsb.org/structure/3RPR | HTTP 200 |
| 활성 데이터 타겟 (ChEMBL) | https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL301/ | HTTP 200 |
| 질환 맥락 리뷰 (JCI) | https://doi.org/10.1172/JCI207631 | **자동 조회 503** — 브라우저로 열어 확인 |
| 임상시험 (tegtociclib) | https://clinicaltrials.gov/study/NCT04553133 | **자동 조회 실패**(로컬 TLS 인증서 폐기 목록 오프라인) — 브라우저로 열어 확인 |

마지막 두 건은 **이 컴퓨터에서 자동 조회가 막힌 것이고 URL 이 틀렸다는 뜻이 아니다.**
확인하지 못한 것을 확인한 것처럼 적지 않기 위해 상태를 그대로 남긴다.

### 세 출처가 같은 단백질을 가리키는지 대조했다

| 항목 | Open Targets | UniProt | PDB 3RPR |
|---|---|---|---|
| 식별자 | ENSG00000123374 | P24941 (swissprot) | `DBREF ... UNP P24941` |
| 종 | — | Homo sapiens 9606 | `SOURCE HOMO SAPIENS` 9606 |
| 유전자 | CDK2 | CDK2 | `GENE: CDK2` |
| 서열 길이 | — | 298 | `DBREF ... 1 298` |

Open Targets 의 `proteinIds` 에 `P24941 (uniprot_swissprot)` 가 있어 세 출처가 일치한다.
UniProt 은 CDK2 를 "세포주기 조절에 관여하는 세린/트레오닌 인산화효소"로 기술한다
(ATP 결합 포켓이 있는 효소 → 저분자 ATP 경쟁 저해와 도킹의 대상이 된다).

## 후보 타겟 비교 — 왜 CDK2 인가

Open Targets 에서 유방암(MONDO_0007254)에 대한 연관 점수를 같은 방식으로 뽑았다.
**결과는 기대와 달랐고 그대로 적는다.**

| 타겟 | 역할 | Open Targets 연관 점수 | 채택 여부 |
|---|---|---|---|
| CDK6 | 세포주기 G1 키나아제 | **0.7441** | 제외 — 이미 승인 약물이 있고, 이 프로젝트의 전제가 그 약물의 내성이다 |
| CDK4 | 세포주기 G1 키나아제 | **0.7325** | 제외 — 같은 이유 |
| CCNE1 | cyclin E1, CDK2 의 조절 소단위 | **0.5125** | 제외 — 사이클린은 ATP 포켓이 없어 저분자 ATP 경쟁 저해·도킹 대상이 아니다 |
| **CDK2** | cyclin E1–CDK2 촉매 소단위 | **0.1426** | **채택** |
| CDK1 | 세포주기 M기 키나아제 | 0.1421 | 제외 — 정상 세포 분열에 필수라 선택성 확보가 어렵다 |

**CDK2 의 집계 점수(0.1426)는 CDK4/6 보다 5배 낮다.** CDK2 전체 연관 질환 668개
중에서도 유방암은 7위이고 상위는 신경퇴행성 질환이다
(`opentargets_CDK2_associated_diseases.json`).

이 수치를 숨기지 않고 해석을 적는다. Open Targets 점수는 **유방암 전체**에 대한
문헌·유전학 증거의 집계다. 이 프로젝트의 질문은 거기서 좁혀진
**"CDK4/6 억제제에 내성을 획득한 HR+/HER2−"** 하위유형이며, 그 맥락에서
cyclin E1–CDK2 축이 내성 기전으로 수렴한다는 것이 아래 리뷰의 요지다.
**집계 점수가 낮은 것은 CDK2 가 틀린 표적이라는 뜻이 아니라, 승인 약물이 없고
증거가 최근에 쌓이는 단계라는 뜻으로 읽는다.** CCNE1 이 0.5125 로 비교적 높은 것이
이 축의 질환 연관성을 뒷받침한다.

**한계**: Open Targets 점수는 하위유형별 내성 맥락을 반영하지 않는다. 이 선정의
직접 근거는 점수가 아니라 아래 리뷰이고, Open Targets 는 교차 확인용으로 썼다.

## 타겟
CDK2 (CHEMBL301, Homo sapiens, SINGLE PROTEIN)

### 질환 맥락
CDK4/6 억제제 내성 HR+/HER2− 전이성 유방암.
CDK4/6 억제제와 내분비 치료가 HR+ 전이성 유방암의 표준 치료이나
대부분 환자가 내성을 획득하며, 그 기전이 cyclin E-CDK2 활성화이다.
내성 종양은 세포주기 의존성이 CDK2로 이동하므로 CDK2가 유효한 표적이 된다.

### 미충족 수요 확인 (2026-11-13 문헌 확인)
**승인된 선택적 CDK2 억제제는 아직 없다.** 임상 단계 후보는 다음과 같이 1상~2상에 있다.

| 후보 | 개발사 | 단계 |
|---|---|---|
| tegtociclib (PF-07104091) | Pfizer | 1/2a상 (NCT04553133) |
| INCB123667 | Incyte | 1상 (NCT05238922) |
| INX-315 | Incyclix Bio | 1/2상 (NCT05735080) |
| BG-68501 | BeOne Medicines | 1a/1b상 (NCT06257264) |
| BLU-222 | Blueprint | 1/2상 — 전략적 이유로 개발 중단 |
| AVZO-021, AZD8421, ECI830, NKT3447 | — | 1상 |

출처: Seriak D, Kim JY, Shapiro GI, Giordano A.
"Next-generation CDK inhibitors in HR+/HER2− breast cancer."
*J Clin Invest.* 2026;136(20):e207631. doi:10.1172/JCI207631 (2026-10-15)

같은 리뷰는 CDK4/6 억제제 내성의 여러 기전이 **CDK2 활성 상승으로 수렴**한다고 정리한다
("Many resistance mechanisms converge on elevated CDK2 activity, including cyclin E1
overexpression"). CCNE1 증폭으로 Rb 인산화와 S기 진입이 회복되는 경로가 그 예다.

즉 표적 자체는 타당성이 확립돼 있으나 **승인 약물이 없는 단계**이므로,
계산 스크리닝으로 새 출발 구조의 우선순위를 매기는 작업에 의미가 있다.
다만 임상 후보가 다수 존재하므로 "미충족 수요가 전혀 해결되지 않았다"고 쓰지는 않는다.

## 활성 데이터 수집
스크립트: `scripts/01_fetch_chembl_cdk2.py`
ChEMBL에서 IC50 / Ki / Kd 수집 → 원본 5,367건
(IC50 3,692 / Ki 1,210 / Kd 465)

### 정제 단계별 제거
| 단계 | 제거 | 잔여 |
|---|---|---|
| SMILES 누락 | 6 | 5,361 |
| 활성값 누락 | 58 | 5,303 |
| nM 외 단위 | 52 | 5,251 |
| 부등호(>, <) 데이터 | 1,727 | 3,524 |
| 분자 단위 중앙값 통합 | — | 2,724개 분자 |

### 최종 데이터셋
- 분자 수: 2,724
- 활성 (pActivity ≥ 6.0, IC50 ≤ 1 μM): 1,788 (65.6%)
- 비활성: 936 (34.4%)
- pActivity 범위: 1.80 ~ 10.05
- pActivity 중앙값: 6.49 (IC50 약 320 nM)

출력 파일: `experiment/01_chembl_cdk2_activity.csv`

## 결정 사항과 근거

**세 지표(IC50 / Ki / Kd) 통합**
IC50 단독으로는 데이터가 부족하여 통합. 세 지표는 측정 방식이 달라
엄밀히 동일 척도가 아니며, 이로 인한 오차를 감수한 선택이다.

**부등호 데이터 제외**
`>10000 nM` 형태의 1,727건(32%)은 정확한 수치가 아니어서 회귀 학습에 부적합.
다만 확실한 비활성 사례이므로, 모델 성능이 부족할 경우
비활성 라벨로 재활용해 데이터를 약 4,400건까지 확대할 수 있다.

**활성 기준 pActivity 6.0 (IC50 1 μM)**
신약 후보 스크리닝에서 통용되는 기준.

**로그 공간 중앙값 통합**
동일 분자의 반복 측정은 pActivity(로그 스케일)의 중앙값으로 통합.
농도의 산술평균이 아닌 기하평균에 해당하며, 활성 데이터 처리의 표준 방식이다.

## 학습용 분할 — scaffold split
스크립트: `scripts/04_scaffold_split.py` → `experiment/04_split/`

표준화(염 제거 → 중성화 → 정규 SMILES)와 중복 제거를 **분할 전에** 수행했다.
2,724개 → 중복 구조 3개 통합 → **2,721개**, Murcko scaffold **1,173종**.

| split | 분자 수 | 비율 | 활성 | 활성 비율 | scaffold 수 | pActivity 중앙값 |
|---|---|---|---|---|---|---|
| train | 2,176 | 80.0% | 1,483 | 68.2% | 628 | 6.56 |
| val | 272 | 10.0% | 143 | 52.6% | 272 | 6.02 |
| test | 273 | 10.0% | 159 | 58.2% | 273 | 6.13 |

- 같은 골격이 두 split 에 걸치지 않는다 (교집합 전부 0, 검증 완료)
- val·test 는 전부 단일 분자 골격이므로 **test 의 모든 분자는 처음 보는 골격**이다
- 무작위 분할을 쓰지 않은 이유: CDK2 억제제는 같은 골격의 유사체가 몰려 있어
  무작위로 나누면 test 에 train 과 거의 같은 분자가 들어가 성능이 부풀려진다.
  그 모델로 142만 개를 거르면 실패한다.

## 단백질 구조 선정

**선정: 3RPR** (1.75 Å, 리간드 25Z, chain A 단독)
- 관측 잔기 282 / SEQRES 306, 물 분자 217개
- 결손 구간: 37-44, 155-162

### 3RPR 은 wild type 사람 CDK2 다 — 변이가 없다

변이 구조를 쓰면 쓴 근거가 따로 필요하다. 이 프로젝트는 wild type 을 썼고,
RCSB 원본 `3RPR.pdb` 의 헤더 레코드로 직접 확인했다.

| 레코드 | 내용 | 뜻 |
|---|---|---|
| `DBREF` | `UNP P24941 CDK2_HUMAN 1 298` | UniProt P24941(사람 CDK2) 1–298 전체와 대응한다 |
| `SOURCE` | `ORGANISM_SCIENTIFIC: HOMO SAPIENS`, `TAXID: 9606`, `GENE: CDK2` | 사람 CDK2 다 |
| `SEQADV` | 8개 전부 `EXPRESSION TAG` (잔기 −7 ~ 0) | **`ENGINEERED MUTATION` 항목이 하나도 없다** |
| 파일 전체 | `mutation` 문자열 0회 | 점 변이가 기재되지 않았다 |

`SEQADV` 는 UniProt 서열과 다른 자리를 기재하는 레코드다. 변이가 있으면 여기에
`ENGINEERED MUTATION` 으로 적힌다. 3RPR 의 8개는 전부 발현 태그이고,
대장균 발현 벡터 pGEX6P-1 의 GST 절단 흔적(잔기 −7 ~ 0)이다.
**CDK2 서열 자체(1–298)에는 치환이 없다.**

태그 8잔기는 N 말단 밖(−7 ~ 0)에 있고 포켓 잔기는 Ile10 ~ Asp145 이므로
도킹 박스와 겹치지 않는다. SEQRES 306 = CDK2 298 + 태그 8 로 수가 맞는다.

**이 구조로 답할 수 없는 것**: 변이 특이적 작용은 판정할 수 없다. CDK2 변이체에
대한 선택성이나 내성 기전을 묻는다면 그 변이 구조를 따로 구해야 한다.
이 프로젝트의 질문은 CDK4/6 억제제 내성 환경에서 **wild type CDK2** 를 저해하는
후보의 우선순위이므로 wild type 이 맞는 선택이다.

**탈락 사유**
| PDB | 해상도 | 탈락 사유 |
|---|---|---|
| 6INL | 1.75 Å | 결손 구간 148-162가 포켓 잔기 Asp145 직후에 위치 |
| 5L2W | 2.80 Å | 해상도 부족, cyclin E 동반으로 불필요하게 복잡 (B사슬 57-87 결손) |

**포켓 잔기 (리간드 5 Å 이내, 21개)**
Ile10, Gly11, Glu12, Gly13, Val18, Ala31, Lys33, Val64, Phe80, Glu81,
Phe82, Leu83, His84, Gln85, Asp86, Lys89, Gln131, Asn132, Leu134,
Ala144, Asp145
→ CDK2의 전형적인 ATP 결합 부위. 세 구조에서 거의 동일하게 관측됨.

**도킹 박스 (GNINA 설정)**
```
center_x = 92.37   size_x = 16.1
center_y = 80.29   size_y = 15.8
center_z = -47.95  size_z = 16.5
```
리간드 25Z의 중원자 바운딩 박스에 8 Å 여유를 적용한 값.

**유의 사항**
3RPR의 결손 구간 37-44는 포켓 잔기로부터 서열상 4잔기 거리에 있다.
도킹 결과에 이상이 관찰될 경우 해당 구간의 모델링 보완을 고려한다.

## 보고서 작성 시 참고
- 데이터 정제 단계별 제거 건수는 깔때기(funnel) 시각화의 1단계 자료로 사용한다.
- 세 지표 통합에 따른 오차 가능성은 한계로 명시한다.
- 5L2W의 dinaciclib은 임상 화합물이므로 최종 후보와의 비교 대상으로 활용한다.

## 도구·데이터베이스 원 논문 (12/21 확인)

보고서 11장 참고문헌에 싣는다. **전부 2026-12-21 에 1차 출처에서 DOI·권호·연도를
확인했다.** 기억으로 적은 것은 하나도 없다. 확인되지 않은 문헌은 싣지 않는다.

| # | 도구·DB | 문헌 | DOI | 쓰인 곳 |
|---|---|---|---|---|
| 1 | ChEMBL | Zdrazil B, et al. The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180–D1192 | `10.1093/nar/gkad1004` | 3장 데이터, 1단계 라이브러리 |
| 2 | GNINA | McNutt AT, Li Y, Meli R, Aggarwal R, Koes DR. GNINA 1.3: the next increment in molecular docking with deep learning. J Cheminform. 2025;17:28 | `10.1186/s13321-025-00973-x` | 6장 도킹 (쓴 버전 v1.3.3) |
| 3 | Chemprop | Heid E, et al. Chemprop: A Machine Learning Package for Chemical Property Prediction. J Chem Inf Model. 2024;64(1):9–17 | `10.1021/acs.jcim.3c01250` | 5장 D-MPNN |
| 4 | ChemBERTa-2 | Ahmad W, Simon E, Chithrananda S, Grand G, Ramsundar B. ChemBERTa-2: Towards Chemical Foundation Models. arXiv:2209.01712 | `10.48550/arXiv.2209.01712` | 5장 트랜스포머 2종 |
| 5 | REINVENT 4 | Loeffler HH, He J, Tibo A, Janet JP, Voronov A, Mervin LH, Engkvist O. Reinvent 4: Modern AI–driven generative molecule design. J Cheminform. 2024;16:20 | `10.1186/s13321-024-00812-5` | 9장 생성 |
| 6 | PDB 3RPR 구조 | Schonbrunn E, et al. Development of highly potent and selective diaminothiazole inhibitors of cyclin-dependent kinases. J Med Chem. 2013;56:3768–3782 | `10.1021/jm301234k` | 2장 구조 선정 |
| 7 | ADMET-AI | Swanson K, et al. ADMET-AI: A machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics. 2024 | `10.1093/bioinformatics/btae416` | 8장 ADMET |

**논문이 없는 것은 공식 문서로 구분해 적는다.** 섞지 않는다.

| 도구 | 출처 | 쓰인 곳 |
|---|---|---|
| RDKit | 공식 문서 `https://www.rdkit.org` (원 논문 없음) | 1·3단계 |
| REINVENT prior 가중치 | Zenodo `10.5281/zenodo.15641297` (데이터셋 DOI) | 9장 |
| ChEMBL 37 배포본 | 릴리스 노트 `experiment/00_target_evidence/chembl_37_release_notes_excerpt.txt` | 1장·4장 |

⚠ **3RPR 의 1차 문헌은 2013 년 J Med Chem 이다.** 구조 자체는 2011-04-27 기탁,
2012-10-31 공개이므로 **기탁 연도를 문헌 연도로 적지 않는다.**

⚠ **GNINA 는 1.3 논문을 인용하고 쓴 버전은 v1.3.3 이라고 함께 적는다.**
논문 버전과 실행 버전이 다르다는 것을 숨기지 않는다.
