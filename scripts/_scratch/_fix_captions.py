# -*- coding: utf-8 -*-
import docx, sys, io, re
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

# 그림 번호 → 원본 파일명 매핑 (experiment/06_figures/ 기준)
fig_orig = {
    1: 'fig6_pipeline_funnel.png',
    2: 'fig2_model_comparison.png',
    3: 'fig4_ml_screen.png',
    4: 'fig1_redocking.png',
    5: 'fig8_docking_scores.png',
    6: 'fig5_diversity.png',
    7: 'fig10_candidates.png',
    8: 'fig9_admet_funnel.png',
    9: 'fig11_reinvent_space.png',
}

def fix_caption(i, t):
    m = re.match(r'^(그림\s+\d+)\.(.+)$', t)
    if not m:
        return t
    num = int(re.match(r'그림\s+(\d+)', m.group(1)).group(1))
    body = m.group(2).strip()
    orig = fig_orig.get(num)
    if not orig:
        return t
    if '(원본:' in body:
        return t  # 이미 있으면 스킵
    if not body.endswith('.'):
        body += '.'
    new_t = '%s. (원본: experiment/06_figures/%s)' % (m.group(1), orig)
    return new_t

changed = 0
for i, t in enumerate(texts):
    if t.startswith('그림'):
        new_t = fix_caption(i, t)
        if new_t != t:
            paras[i].text = new_t
            texts[i] = new_t
            changed += 1
            log('수정 문단 %d: %s' % (i, new_t.encode('utf-8','replace').decode('utf-8','replace')))

d.save(docx_path)
log('수정 개수: %d' % changed)
