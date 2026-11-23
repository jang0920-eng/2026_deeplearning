# 타겟·구조 근거 원자료

`skill/01_data.md` 의 타겟·구조 선정 절이 인용하는 원자료다.
AI 답변이 아니라 **공개 데이터베이스 응답을 그대로** 저장했다 (수집 2026-11-23).

| 파일 | 출처 | 확인한 것 |
|---|---|---|
| `opentargets_CDK2_associated_diseases.json` | Open Targets Platform GraphQL v4 | CDK2(ENSG00000123374)의 연관 질환 668개 중 상위 25개와 점수 |
| `opentargets_breastcancer_target_scores.json` | Open Targets Platform GraphQL v4 | 유방암(MONDO_0007254)에 대한 후보 타겟 5개의 연관 점수 |
| `uniprot_P24941.json` | UniProt REST | P24941 = CDK2_HUMAN, Homo sapiens(9606), 298잔기, 세린/트레오닌 인산화효소 |
| `3RPR_rcsb_original.pdb` | RCSB PDB | 도킹에 쓴 구조의 원본. 헤더로 wild type 확인 |
| `3RPR_wildtype_evidence.txt` | 위 파일에서 발췌 | TITLE·COMPND·SOURCE·DBREF·SEQADV |

## 세 출처가 서로 맞는지 대조한 결과

| 항목 | Open Targets | UniProt | PDB 3RPR |
|---|---|---|---|
| 식별자 | ENSG00000123374 | P24941 (swissprot) | `DBREF ... UNP P24941` |
| 종 | — | Homo sapiens 9606 | `SOURCE HOMO SAPIENS` 9606 |
| 유전자 | CDK2 | CDK2 | `GENE: CDK2` |
| 서열 길이 | — | 298 | `DBREF ... 1 298` |

Open Targets 의 `proteinIds` 에 `P24941 (uniprot_swissprot)` 가 있어 세 출처가
같은 단백질을 가리킨다. 활성 데이터의 ChEMBL301 도 같은 타겟이다.

재수집 방법은 `README.md` 가 아니라 이 폴더의 `refetch.md` 에 적었다.
