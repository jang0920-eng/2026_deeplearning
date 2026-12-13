# -*- coding: utf-8 -*-
import docx, sys, io
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
targets = [3,73,104,121,145,174,183]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')
for i in targets:
    log('문단 %d: %r' % (i, texts[i][:90].encode('utf-8','replace').decode('utf-8','replace')))
    # 주변 문단も 같이 보기
    for j in range(max(0,i-1), min(len(texts), i+2)):
        if j == i:
            log('   >> %d: %s' % (j, texts[j][:90].encode('utf-8','replace').decode('utf-8','replace')))
