# -*- coding: utf-8 -*-
import docx, sys, io, re
from docx.oxml.ns import qn
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

# 1) paragraph-level pageBreakBefore
pb_paras = []
for i,p in enumerate(d.paragraphs):
    pPr = p._p.pPr
    if pPr is not None:
        pb = pPr.find(qn('w:pageBreakBefore'))
        if pb is not None:
            pb_paras.append((i, p.text.strip()[:80]))
log('paragraph-level pageBreakBefore 개수: %d' % len(pb_paras))
for i,t in pb_paras:
    log('  %d: %s' % (i, t.encode('utf-8','replace').decode('utf-8','replace')))

# 2) run-level <w:br w:type="page"/>
br_runs = []
for i,p in enumerate(d.paragraphs):
    for r in p.runs:
        brs = r._r.findall(qn('w:br'))
        for br in brs:
            if br.get(qn('w:type')) == 'page':
                br_runs.append((i, p.text.strip()[:80]))
log('run-level page break 개수: %d' % len(br_runs))
for i,t in br_runs:
    log('  %d: %s' % (i, t.encode('utf-8','replace').decode('utf-8','replace')))

# 3) sectPr 기반 페이지 나누기 확인
log('섹션 수(sectPr): %d' % len(d.sections))
