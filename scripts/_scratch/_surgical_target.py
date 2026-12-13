# -*- coding: utf-8 -*-
import docx, re, sys, io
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
        if num not in seen and 1 <= num <= 11:
            title_idx[num] = i
            seen.add(num)
order = sorted(title_idx)
ranges = []
for pos, k in enumerate(order):
    s = title_idx[order[pos-1]] + 1 if pos > 0 else 0
    e = title_idx[k]
    ranges.append((k, s, e))
ranges.append((11, title_idx[order[-1]]+1, len(paras)))

def is_body(t):
    return (t and not re.match(r'^\d+\.\s', t)
            and not re.match(r'^\d+\.\d+', t)
            and not re.match(r'^그림\s+\d+\.', t)
            and not re.match(r'^표\s+\d+\.', t))

targets = {3,4,7,10,11}
for k,s,e in ranges:
    if k not in targets:
        continue
    body = [i for i in range(s,e) if is_body(texts[i])]
    tot = sum(len(texts[i].replace(' ','').replace('\n','')) for i in body)
    log('섹션 %d: 본문 %d자 (상한 %d) 문단 %d개' % (k, tot, {3:800,4:600,7:1400,10:900,11:250}[k], len(body)))
    for i in body:
        c = len(texts[i].replace(' ','').replace('\n',''))
        log('  [%d자] %s' % (c, texts[i][:120].encode('utf-8','replace').decode('utf-8','replace')))
    log('')
