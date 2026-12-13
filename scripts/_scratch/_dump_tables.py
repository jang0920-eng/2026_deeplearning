# -*- coding: utf-8 -*-
import docx, re, sys, io, zipfile
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

tables = d.tables
log('표 개수: %d' % len(tables))
for ti, tbl in enumerate(tables):
    rows_text = []
    for r in tbl.rows:
        cells = [c.text.strip().replace('\n',' ') for c in r.cells]
        rows_text.append(' | '.join(cells))
    joined = '\n'.join(rows_text)
    log('--- 표 %d (%d행) ---' % (ti+1, len(tbl.rows)))
    log(joined[:400].encode('utf-8','replace').decode('utf-8','replace'))
