# -*- coding: utf-8 -*-
import docx, re, sys, io
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

for i,t in enumerate(texts):
    if t and re.match(r'^(\d+)\.\s', t) and not re.match(r'^\d+\.\d+', t):
        log('%d: [%s]' % (i, t[:80].encode('utf-8','replace').decode('utf-8','replace')))
