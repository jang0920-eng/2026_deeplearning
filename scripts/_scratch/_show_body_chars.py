# -*- coding: utf-8 -*-
import docx, re, sys, collections, zipfile
import io

docx_path = 'report/final.docx'
d = docx.Document(docx_path)

paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]

out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def l(msg): out.write(msg + '\n')

sec_start_idx = {}
for i, t in enumerate(texts):
    m = re.match(r'^(\d+)\.\s', t)
    if m and not re.match(r'^\d+\.\d+', t):
        sec_start_idx[int(m.group(1))] = i

sec_limits = {1:600,2:1400,3:800,4:600,5:1600,6:1600,7:1400,8:1400,9:1000,10:900,11:250}

def is_body(t):
    return (t
            and not re.match(r'^\d+\.\s', t)
            and not re.match(r'^\d+\.\d+', t)
            and not re.match(r'^그림\s+\d+\.', t)
            and not re.match(r'^표\s+\d+\.', t))

nxt = {k: v for k, v in sec_start_idx.items()}
keys = sorted(sec_start_idx)
starts = []
for k in keys:
    v = sec_start_idx[k]
    starts.append((k, v))
starts.append((None, len(paras)))

for idx in range(len(starts)-1):
    k, s = starts[idx]
    _, e = starts[idx+1]
    body_idxs = [i for i in range(s+1, e) if is_body(texts[i])]
    total = sum(len(texts[i].replace(' ','').replace('\n','')) for i in body_idxs)
    lim = sec_limits.get(k, 99999) if k is not None else 0
    l('섹션 %s: 본문 %d자 / 상한 %d  [%s]' % (k if k is not None else '?', total, lim, '초과' if total>lim else 'OK'))
    for i in body_idxs:
        c = len(texts[i].replace(' ','').replace('\n',''))
        l('  [%d자] %s' % (c, texts[i][:140].encode('utf-8', errors='replace').decode('utf-8', errors='replace')))
    l('')
