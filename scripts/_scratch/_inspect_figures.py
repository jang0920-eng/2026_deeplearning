# -*- coding: utf-8 -*-
import docx, sys, io
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

for i,t in enumerate(texts):
    if t.startswith('그림'):
        log('문단 %d: [%s]' % (i, t.encode('utf-8','replace').decode('utf-8','replace')))
