import docx, re, sys, collections, zipfile

sys.stdout.reconfigure(encoding='utf-8')
docx_path = 'report/final.docx'
d = docx.Document(docx_path)

paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]

sec_start_idx = {}
for i, t in enumerate(texts):
    m = re.match(r'^(\d+)\.\s', t)
    if m and not re.match(r'^\d+\.\d+', t):
        sec_start_idx[int(m.group(1))] = i

max_idx = len(paras) - 1
def section_range(k):
    s = sec_start_idx.get(k)
    if s is None:
        return None
    nxt = sorted([v for v in sec_start_idx.values() if v > s])
    e = nxt[0] if nxt else max_idx
    return (s, e)

# 본문 문단 인덱스 → 섹션 배정 (제목·소제목·캡션 제외 문단)
# 각 문단이 어느 섹션에 속하는지 표시
para_section = {}
for k in sorted(sec_start_idx):
    s, e = section_range(k)
    for i in range(s+1, e+1):
        t = texts[i]
        if t and not re.match(r'^\d+\.\s', t) and not re.match(r'^\d+\.\d+', t) \
           and not re.match(r'^그림\s+\d+\.', t) and not re.match(r'^표\s+\d+\.', t):
            para_section[i] = k

# 섹션별 문단 인덱스 목록
sec_paras = collections.defaultdict(list)
for i, k in para_section.items():
    sec_paras[k].append(i)

limits = {'1':(600,1,0),'2':(1400,4,0),'3':(800,2,0),'4':(600,1,1),
          '5':(1600,3,1),'6':(1600,4,2),'7':(1400,2,2),'8':(1400,3,2),
          '9':(1000,3,1),'10':(900,0,0),'11':(250,1,0)}

# target body 상한
body_target = {k: limits[str(k)][0] for k in range(1,12)}
# 우선 줄여야 할 초과 섹션
over = {k: len(''.join(texts[i] for i in idx).replace(' ','').replace('\n','')) - body_target[k]
        for k, idx in sec_paras.items() if len(''.join(texts[i] for i in idx).replace(' ','').replace('\n','')) > body_target[k]}
print("초과 섹션(본문자 초과량):", over)
