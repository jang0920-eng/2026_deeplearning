import docx, re, sys, collections

sys.stdout.reconfigure(encoding='utf-8')
docx_path = 'report/final.docx'
d = docx.Document(docx_path)

paras = list(d.paragraphs)
N = len(paras)
texts = [p.text.strip() for p in paras]

# 섹션 제목 문단 위치
sec_start_idx = {}
for i, t in enumerate(texts):
    m = re.match(r'^(\d+)\.\s', t)
    if m and not re.match(r'^\d+\.\d+', t):
        sec_start_idx[int(m.group(1))] = i

# 섹션 끝은 다음 섹션 시작 직전 (또는 문서 끝)
max_idx = N - 1
def section_range(k):
    start = sec_start_idx.get(k)
    if start is None:
        return None
    nxt = [v for v in sec_start_idx.values() if v > start]
    end = nxt[0] if nxt else max_idx
    return (start, end)

# 그림·표 캡션 감지
fig_re = re.compile(r'^그림\s+\d+\.')
tbl_re = re.compile(r'^표\s+\d+\.')

fig_by_sec = collections.defaultdict(int)
tbl_by_sec = collections.defaultdict(int)
body_chars_by_sec = {}

limits = {'1':(600,1,0),'2':(1400,4,0),'3':(800,2,0),'4':(600,1,1),
          '5':(1600,3,1),'6':(1600,4,2),'7':(1400,2,2),'8':(1400,3,2),
          '9':(1000,3,1),'10':(900,0,0),'11':(250,1,0)}

for k in sorted(sec_start_idx):
    rng = section_range(k)
    if not rng:
        continue
    start, end = rng
    body_chars = 0
    for i in range(start+1, end+1):
        t = texts[i]
        if not t:
            continue
        if fig_re.match(t) or tbl_re.match(t):
            continue  # 캡션은 본문 글자에서 제외
        if re.match(r'^\d+\.\d+', t):
            continue  # 소제목도 제외
        # 표 내용 문단은 docx 에서 표와 별도 문단으로 안 들어온다:
        # python-docx paragraphs 는 표 내부 셀 텍스트를 포함하지 않는다.
        body_chars += len(t.replace(' ', '').replace('\n', ''))
    body_chars_by_sec[k] = body_chars

    # 캡션 카운트 (섹션 범위 내)
    figs = 0
    tbls = 0
    for i in range(start, end+1):
        t = texts[i]
        if fig_re.match(t):
            figs += 1
        elif tbl_re.match(t):
            tbls += 1
    fig_by_sec[k] = figs
    tbl_by_sec[k] = tbls

total_body = 0
total_tbl = 0
total_fig = 0

print("섹션별 분량 점검 (본문자=공백 제외 문단 글자, 캡션·표 내용 제외)")
print("섹션 | 본문자 | 상한 | 표 | 상한 | 그림 | 상한 | 판정")
for k in sorted(sec_start_idx):
    b = body_chars_by_sec.get(k, 0)
    t = tbl_by_sec.get(k, 0)
    f = fig_by_sec.get(k, 0)
    bmax, tmax, fmax = limits[str(k)]
    b_ok = 'OK' if b <= bmax else f'초과(+{b-bmax})'
    t_ok = 'OK' if t <= tmax else f'초과(+{t-tmax})'
    f_ok = 'OK' if f <= fmax else f'초과(+{f-fmax})'
    verdict = 'OK' if (b_ok=='OK' and t_ok=='OK' and f_ok=='OK') else '초과'
    print(f"{k} | {b} | {bmax} | {t} | {tmax} | {f} | {fmax} | {verdict}")
    total_body += b
    total_tbl += t
    total_fig += f

print(f"\n합계: 본문자 {total_body} / 상한 11250  표 {total_tbl} / 상한 24  그림 {total_fig} / 상한 9")
print("문서 전체 표 개수(d.tables):", len(d.tables))
print("문서 전체 그림 임베드(r:embed):", len(re.findall(r'r:embed',
      __import__('zipfile').ZipFile(docx_path).read('word/document.xml').decode('utf-8'))))
