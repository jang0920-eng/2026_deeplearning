# -*- coding: utf-8 -*-
import docx, re, sys, io, zipfile
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

title_idx = {}
seen = set()
for i,t in enumerate(texts):
    m = re.match(r'^(\d+)\.\s', t)
    if m:
        num = int(m.group(1))
        if num not in seen and 1<=num<=11:
            title_idx[num]=i; seen.add(num)
order = sorted(title_idx)
def body_range(k):
    nxt=None
    for n in order:
        if n>k: nxt=n; break
    e = title_idx[nxt] if nxt else len(texts)
    return (title_idx[k]+1, e)
def is_body(t):
    return (t and not re.match(r'^\d+\.\s', t)
            and not re.match(r'^\d+\.\d+', t)
            and not re.match(r'^그림\s+\d+\.', t)
            and not re.match(r'^표\s+\d+\.', t))
def body(k):
    s,e = body_range(k)
    return [(i, texts[i]) for i in range(s,e) if is_body(texts[i])]

# 현재 섹션 2·6·8·9의 본문 문단 출력
for k in (2,6,8,9):
    log('섹션 %d:' % k)
    for i,t in body(k):
        c = len(t.replace(' ','').replace('\n',''))
        log('  [%d자] %s' % (c, t[:120].encode('utf-8','replace').decode('utf-8','replace')))
    log('')
