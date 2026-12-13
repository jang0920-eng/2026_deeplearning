# -*- coding: utf-8 -*-
import docx, re, sys, collections, zipfile
import io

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

para_section = {}
for k in sorted(sec_start_idx):
    s, e = section_range(k)
    for i in range(s+1, e+1):
        t = texts[i]
        if (t
            and not re.match(r'^\d+\.\s', t)
            and not re.match(r'^\d+\.\d+', t)
            and not re.match(r'^그림\s+\d+\.', t)
            and not re.match(r'^표\s+\d+\.', t)):
            para_section[i] = k

sec_paras = collections.defaultdict(list)
for i, k in para_section.items():
    sec_paras[k].append(i)

limits = {1:600,2:1400,3:800,4:600,5:1600,6:1600,7:1400,8:1400,9:1000,10:900,11:250}
tbl_limits = {1:1,2:4,3:2,4:1,5:3,6:4,7:2,8:3,9:3,10:0,11:1}
fig_limits = {1:0,2:0,3:0,4:1,5:1,6:2,7:2,8:2,9:1,10:0,11:0}

def bcount(t):
    return len(t.replace(' ','').replace('\n',''))

body_total = {k: sum(bcount(texts[i]) for i in idx) for k, idx in sec_paras.items()}
fig_by_sec = {}
tbl_by_sec = {}
for k in sorted(sec_start_idx):
    s, e = section_range(k)
    figs = sum(1 for i in range(s, e+1) if re.match(r'^그림\s+\d+\.', texts[i]))
    tbls = sum(1 for i in range(s, e+1) if re.match(r'^표\s+\d+\.', texts[i]))
    fig_by_sec[k] = figs
    tbl_by_sec[k] = tbls

out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def l(msg): out.write(msg + '\n')

l('섹션 | 본문자 | 상한 | 표 | 상한 | 그림 | 상한 | 판정')
for k in sorted(sec_start_idx):
    b = body_total.get(k, 0)
    t = tbl_by_sec.get(k, 0)
    f = fig_by_sec.get(k, 0)
    bm, tm, fm = limits[k], tbl_limits[k], fig_limits[k]
    b_ok = 'OK' if b <= bm else '초과'
    t_ok = 'OK' if t <= tm else '초과'
    f_ok = 'OK' if f <= fm else '초과'
    verdict = 'OK' if (b_ok=='OK' and t_ok=='OK' and f_ok=='OK') else '초과'
    l('%d | %d | %d | %d | %d | %d | %d | %s' % (k, b, bm, t, tm, f, fm, verdict))
l('합계 본문자: %d / 11250' % sum(body_total.values()))
l('합계 표(캡션): %d / 24' % sum(tbl_by_sec.values()))
l('합계 그림(캡션): %d / 9' % sum(fig_by_sec.values()))
l('문서.tables: %d, r:embed: %d' % (len(d.tables), len(re.findall(r'r:embed', zipfile.ZipFile(docx_path).read('word/document.xml').decode('utf-8')))))
