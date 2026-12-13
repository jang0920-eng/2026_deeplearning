# W13·W12 요구사항 전체 대조표

교수님 배포 자료를 29쪽 전부 저장소와 대조한 결과다 (2026-11-23).
**질문이 올 때마다 조금씩 확인하지 않기 위해 한 번에 끝내고 여기에 적었다.**

출처: `W13_기말프로젝트_실습_개선판2.pdf` (29쪽), `W12.pdf` (4쪽),
`W13_학생실습_보고서예시포함` (실습 ZIP)

배점 (W13 29쪽 · W12 4쪽과 동일 분류)

| 항목 | 배점 |
|---|---|
| 모델 활용 다양성 | 30 |
| 보고서 가독성 | 30 |
| 스킬 재현성 | 20 |
| 추가 점수 (타겟·질환 탐색 다양성) | 20 |

---

## 충족 (근거 파일까지 확인)

| 쪽 | 요구 | 어디서 확인되는가 |
|---|---|---|
| 1 | Q1 어떤 질병의 어떤 단백질 | `01_data.md` 타겟·구조 한 줄 요약 |
| 1 | Q2 모델에 무엇을 넣고 어떤 출력을 보았는가 | `03_screening.md` 모델 비교표, `04_admet.md` 판정 기준 |
| 3 | 전체 흐름 (준비 → 타겟 → 거르기 → 예측 → 도킹 → 스킬) | `03_screening.md` 깔때기 전체 |
| 4 | 세 폴더 `experiment/` `skill/` `report/` | 저장소 루트 `cdk2/` 에 셋 다 있다 |
| 4 | ID 와 수가 맞는가 | `experiment/00_counts.csv` + `scripts/00_verify_counts.py` (18항목 일치, 종료 0) |
| 6 | 질병 하위유형까지 좁혔는가 | CDK4/6 억제제 내성 HR+/HER2− 전이성 유방암 |
| 6 | Open Targets 검색 | `experiment/00_target_evidence/opentargets_*.json` |
| 6 | 후보 단백질 2개 이상 + 각각의 근거 | `01_data.md` 후보 타겟 비교 (CDK2·CDK4·CDK6·CCNE1·CDK1) |
| 6 | 근거 URL | `01_data.md` 근거 URL 표 — 7개 중 5개 HTTP 200 확인, 2개는 상태 명시 |
| 6 | UniProt 근거 대조 | `uniprot_P24941.json` — Open Targets·PDB 와 3중 교차 대조 |
| 7 | PDB wild type / mutant 구분 | `01_data.md` — `SEQADV` 8개 전부 EXPRESSION TAG, MUTATION 0개 |
| 7 | 변이 특이적 작용은 답할 수 없다는 한계 | `01_data.md` 같은 절 |
| 8 | Ro5 로 거르기 | `03_screening.md` 1단계 |
| 8 | 전체 → 통과 → 최종 후보 수와 제외 이유 | `07_filter_summary.md` + `00_counts.csv` |
| 9 | 후보별 위반 수와 제외 이유가 파일에 남았는가 | `07_filter_audit_labeled.csv` (`lipinski_violations`·`reason` 열) |
| 9 | Ro5 는 경구 흡수 경험칙이고 결합력·효능이 아니라는 한계 | `03_screening.md` 1단계 |
| 10 | scaffold 선택 규칙 기록 | `03_screening.md` 3단계 — sphere exclusion Tanimoto 0.6, 점수 높은 순 |
| 10 | 같은 골격 대표가 가장 활성 높다는 뜻이 아니다 | `09_diversity_summary.md` 한계 |
| 12 | 단계별 수가 집계 파일과 같은가 | `00_verify_counts.py` 종료 코드 0 |
| 13 | 모델 입력·출력·판정, 점수 방향 | `03_screening.md` 모델 비교표, `04_admet.md` 보는 방향 표 |
| 13 | 다른 척도의 값을 더하지 않았는가 | 4단계는 Vina·CNN 각각 순위로 바꿔 평균 (`02_docking.md`) |
| 14 | 신뢰도(오차) 보고 | 2단계 PR-AUC·ROC-AUC, 5단계 문턱 민감도 2/30/56 |
| 14 | "N개가 결합하거나 안전하다는 결론은 낼 수 없다" | `04_admet.md` 표현 주의, `SKILL.md` §5 |
| 17 | 수용체 전처리 (물·공결정 리간드 제거) | `02_docking.md` §2 — 물 217개 제거, 25Z 분리 |
| 17 | 공결정 리간드 좌표가 탐색 상자 기준 | `02_docking.md` §2 — 25Z 바운딩 박스 + 8 Å |
| 17 | 원래 리간드 재도킹 검증 | `02_docking.md` redocking, `experiment/03_redocking/` |
| 18 | affinity 와 CNN pose score 의 의미가 다르다 | `02_docking.md` §3 — 두 값 모두 저장, ρ = −0.431 실측 |
| 18 | 대표 자세 규칙·실패 ID 저장 | `11_docking_results.csv` (`vina_top`/`vina_best`/`n_poses`), 실패 1개 |
| 18 | 점수는 실험 결합력이 아니다 | `SKILL.md` §5 표현 규칙 |
| 21 | SKILL.md 표지 `name`·`description` | `skill/screening-report/SKILL.md` |
| 21 | 본문에 검산 규칙과 중단 조건 | 같은 파일 §1·§2 (중단 조건 5개) |
| 22 | `/skills` 에서 이름·설명 인식 | OpenCode 에서 확인 (2026-11-23) |
| 23 | 에이전트의 말이 아니라 파일로 직접 대조 | Solar Pro 4 검산 7항목 + `dock_id` 3개 일치 |
| 24 | 실제 결과 파일의 수만 쓴다 / 없으면 중단 | `SKILL.md` §2 중단 조건 1·2 |
| 24 | 근거 이상의 결론 금지, 한계 문장 | `SKILL.md` §5 |
| 24 | 후보별 제외 이유와 실패 기록 | `07_filter_audit_labeled.csv`, `10_ligand_prep_log.csv` |
| 24 | 핵심 결론 앞에, 한 문단 한 메시지 | `05_report_prompt.md` 문장 규칙 |
| 24 | 주장마다 그림·표로 뒷받침 | fig1~fig11 (matplotlib) |
| 25 | 보고서가 아니라 스킬을 고친다 | `CLAUDE.md`, `05_report_prompt.md` 머리말 |
| 26 | `opencode.json` 의 `skills.paths` | `cdk2/opencode.json` |
| 26 | Solar Pro 4 선택, API 키는 `/connect` 에만 | 사용자 확인 (2026-11-23) |
| 29 | 과학적 근거 (질병·타겟·구조 출처) | `00_target_evidence/` + `01_data.md` |
| 29 | 계산 근거 (원자료 → 수 → 예측값 → 판정 역추적) | `00_counts.csv` `source` 열 → 원본 JSON·CSV |
| 29 | 가독성 (matplotlib 그림·표) | fig1~fig11 |
| 29 | 추가 점수 (탐색 다양성) | 3단계 sphere exclusion + 6단계 REINVENT 생성·도킹 (`17_docking_generated/18_comparison.md`) |

---

## 남은 것

| 쪽 | 요구 | 상태 | 비고 |
|---|---|---|---|
| 4·29 | `report/` 에 최종 보고서 (최대 20쪽 DOCX/PDF) | ✅ **완료 (12/13)** | `report/final.docx` · `final.pdf` **18장**. Word 로 실측했다. 표 23개·그림 9개·본문 8,873자. 본문 맑은 고딕 11pt |
| 28·29 | 재생 시험 — 새 폴더 clone + 새 Solar 세션에서 수치 일치 | 🔶 **절반 완료 (12/13)** | **스크립트 수준은 통과.** 새 폴더에 clone 해 `scripts/generate_final_report.py` 를 돌리니 단락 110·표 23·그림 9 가 같고 **본문과 표 내용이 완전히 일치**했다(18장). 저장소 밖 파일에 의존하지 않는다. **남은 것은 새 Solar 세션이 스킬만 읽고 같은 수치를 다시 도출하는가** 다 |
| 11 | 원 구조에서 scaffold 를 강조한 PNG | ✅ **완료 (12/13)** | `fig12_scaffold_highlight.png` (`scripts/19_figures_scaffold.py`). 상위 8개 원 구조에 Bemis-Murcko scaffold 를 주황으로 강조했다. **보고서 §8 에 그림 8 로 넣었다** — `fig10_candidates` 를 대체한다 |
| 19·20 | 직렬 vs 병렬(worker 2개) 경과시간·메모리·실패 수 비교 | **안 했다** | 실습 항목이고 29쪽 배점에는 없다. 도킹은 이미 완료돼 재실행은 Colab 할당량을 쓴다 |

### 왜 19·20쪽을 하지 않았는지

도킹은 Colab 무료 T4 에서 4배치로 나눠 21.7시간에 완주했고 `dock_id` 로 이어 돌렸다.
작업 분할은 했지만 **직렬과 2작업자의 경과시간·메모리를 나란히 재지는 않았다.**
지금 재려면 같은 분자를 다시 도킹해야 하고, `CLAUDE.md` 가 Colab 할당량을
도킹에만 쓰기로 정해 둔 상태에서 생성 분자 50개 도킹이 아직 남아 있다.
**하지 않은 것을 한 것처럼 쓰지 않는다.** 보고서에는 자원 제약 실측
(CNN 채점 비용 짝지은 4쌍 중앙값 63.5초 vs 62.5초 → 도킹 대상 3,000 → 1,000 축소)을 쓴다.
**59.0 vs 60.6 은 11/05 의 폐기된 수치다** (개수가 다른 집합의 중앙값을 비교한 값).
정본은 `skill/02_docking.md` 다.

---

## 이 대조에서 찾아 고친 것

| 찾은 것 | 조치 |
|---|---|
| 근거 URL 이 0개였다 | `01_data.md` 근거 URL 표 추가, 5개 HTTP 200 확인 |
| Open Targets 를 쓰지 않았다 | API 조회 후 원자료 저장. CDK2 점수 0.1426 이 CDK4/6 보다 낮다는 사실 포함 |
| 후보 단백질이 1개였다 | 5개 비교표 + 각 제외 사유 |
| 3RPR 이 wild type 이라는 문장이 없었다 | RCSB 헤더로 확인해 표로 적음 |
| 1,423,957 vs 1,423,956 | `CHEMBL4908809` 특정 + KekulizeException 재현 |
| 깔때기 표 4·5단계가 낡았다 | 996 → 995 → 100 → 30 으로 갱신 |
| 후보별 제외 이유 파일이 없었다 | `07b_filter_audit.py` + `07_filter_audit_labeled.csv` |
| 1,528 vs 1,513 | 차이 전체를 설명 (split dedup 3 + 중복 대표 12), 미설명 0개 |
| "모델 revision 고정" 이 거짓이었다 | 문구 수정 + 가중치 sha256 기록 |
| 집계본만 가리키는 `source` 가 있었다 | 전부 기계가 읽는 JSON·CSV 로 교체 |
