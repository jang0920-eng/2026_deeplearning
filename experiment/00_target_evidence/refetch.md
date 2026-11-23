# 재수집 방법

공개 API 라 인증이 필요하지 않다. 응답은 시점에 따라 점수가 바뀔 수 있으므로
수집 날짜(2026-11-23)와 함께 읽는다.

## Open Targets — CDK2 연관 질환

```
curl -X POST https://api.platform.opentargets.org/api/v4/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{ target(ensemblId:\"ENSG00000123374\"){ approvedSymbol associatedDiseases(page:{index:0,size:25}){ count rows { disease { id name } score } } } }"}'
```

## Open Targets — 유방암에 대한 후보 타겟 비교

```
curl -X POST https://api.platform.opentargets.org/api/v4/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{ disease(efoId:\"MONDO_0007254\"){ id name associatedTargets(Bs:[\"ENSG00000123374\",\"ENSG00000105173\",\"ENSG00000135446\",\"ENSG00000105810\",\"ENSG00000170312\"], page:{index:0,size:20}){ count rows { target { id approvedSymbol approvedName } score } } } }"}'
```

Bs 의 Ensembl ID 는 순서대로 CDK2 · CCNE1 · CDK4 · CDK6 · CDK1 이다.

## UniProt

```
curl https://rest.uniprot.org/uniprotkb/P24941.json
```

## PDB 원본

```
curl -O https://files.rcsb.org/download/3RPR.pdb
grep -E "^(TITLE|COMPND|SOURCE|DBREF|SEQADV)" 3RPR.pdb
```
