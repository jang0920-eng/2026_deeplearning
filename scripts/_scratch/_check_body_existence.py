# -*- coding: utf-8 -*-
import docx, re, sys, io, zipfile
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

# 문단 스타일 + 텍스트 인덱스 출력 (섹션 1~5 구간만)
target_start = 4   # "1. 요약" 문단 인덱스
target_end = 11    # "2. 질환·타겟 선정" 문단 인덱스
for i in range(target_start, target_end):
    p = paras[i]
    t = texts[i]
    sty = p.style.name if p.style else '?'
    log('%d [style=%s] %s' % (i, sty, t[:100].encode('utf-8','replace').decode('utf-8','replace') if t else '(빈 문단)'))

log('\n--- 섹션 1~5 표 안쪽 텍스트가 본문으로 들어가고 있는지 확인 ---')
# 표 셀 텍스트를 섹션별로 배분 (섹션 경계 문단 인덱스로)
sec_start_idx = {}
for i,t in enumerate(texts):
    m = re.match(r'^(\d+)\.\s', t)
    if m and not re.match(r'^\d+\.\d+', t):
        sec_start_idx[int(m.group(1))] = i
keys = sorted(sec_start_idx)
keys.append(None)

def is_caption(t):
    return bool(re.match(r'^(그림|표)\s+\d+\.', t))

sec = 0
for idx in range(len(keys)-1):
    cur, s = keys[idx]
    nxt, e = keys[idx+1]
    if cur is None:
        break
    # 표 셀 텍스트 중 s~e 사이에 배치된 것을 섹션 cur의 본문 글자 수에 포함한다면?
    sec = cur

# 대신: 표의 셀 텍스트 전체 글자 수를 섹션 범위로 나눠 추정
body_from_tables = {}
prev = None
prev_s = None
for cur, s in keys:
    if prev is not None:
        e = s
        # 표 셀 텍스트 총합 중 문단 s~e 구간에 해당하는 표? 
        # python-docx 에서 표의 위치는 paragraphs와 별도로 XML 순서다.
        # 여기선 대략적으로 섹션별 표 개수를 세는 대신, 표 안 글자 수를 전부 세고
        # 섹션이 여러 개면 동등 분배는 부정확하므로 무조건 전체 표 안 글자 수를
        # 본문자 상한과 별도로 취급한다.
    prev = cur
    prev_s = s

# 결론: 지금은 표 안 텍스트를 섹션별로 정확히 배분할 수 없으므로,
# 표 안 텍스트는 "표 내용"으로 간주해 본문 글자 수 상한에서 제외한다(지시문대로).
# 대신 섹션 1~5의 실제 본문 문단 존재 여부를 재확인.
log('섹션 1~5의 본문 문단(paras) 중 비어 있지 않고 캡션·소제목이 아닌 것:')
for i in range(4, 74):
    t = texts[i]
    if not t:
        continue
    if re.match(r'^(그림|표)\s+\d+\.', t) or re.match(r'^\d+\.\d+', t) or re.match(r'^\d+\.\s', t):
        continue
    log('  %d: %s' % (i, t[:90].encode('utf-8','replace').decode('utf-8','replace')))
