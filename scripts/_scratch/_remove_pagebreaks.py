# -*- coding: utf-8 -*-
import docx, sys, io
from docx.oxml.ns import qn
docx_path = 'report/final.docx'
d = docx.Document(docx_path)

removed = 0
for p in d.paragraphs:
    for r in p.runs:
        for br in r._r.findall(qn('w:br')):
            if br.get(qn('w:type')) == 'page':
                r._r.remove(br)
                removed += 1

d.save(docx_path)
print('제거한 page break run:', removed)
