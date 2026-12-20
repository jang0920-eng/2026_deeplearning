#!/usr/bin/env python3
"""보고서 분량을 세어 상한과 대조한다. 넘기면 종료 코드 1 로 멈춘다.

    python scripts/verify_report.py [report/final.docx]

05_report_prompt.md §"다 쓰면 분량을 세어 보고한다" 의 1~4 단계를 수행한다.
쪽수는 세지 않는다 — 여기서는 셀 수 없다. `scripts/count_pages.ps1` 이 센다.

12/21 수정. 이전 판은 셋이 어긋나 있었다.
  1. 캡션("표 1. ...", "그림 1. ...")을 본문자에 넣고 셌다. 지시문은 캡션을 제외한다.
     그래서 11,521자로 나와 상한 11,250자를 넘긴 것처럼 보였다. 실제 본문은 9,542자다.
     이대로 두면 넘기지도 않은 글을 줄이게 된다.
  2. 상한과 판정이 없어 수만 찍고 끝났다. 지시문의 "초과면 저장하지 말고 줄여 다시
     쓴다"가 말뿐이었다. 지금은 종료 코드로 막는다.
  3. 글자 수를 나눈 "추정 페이지 수"를 찍었다. 지시문이 금지한 바로 그 값이다.
     11/30 에 이 값이 6.8장이라고 해서 통과시킨 원고가 실제로 24장이었다. 뺐다.
  4. §1 검산 수치를 print 문에 박아 뒀다. 원자료가 바뀌어도 같은 수를 찍는다.
     00_counts.csv 를 읽어서 찍는다.
"""
import csv
import os
import re
import sys

from docx import Document

# Windows 콘솔(cp949)에서 한글이 깨지는 것을 막는다. 판정 표를 읽어야 하는 스크립트다
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'report', 'final.docx')

# 05_report_prompt.md 의 섹션별 상한 (본문자 / 표 / 그림)
CAPS = {
    '1. 요약':            (600, 1, 0),
    '2. 질환·타겟 선정':   (1400, 4, 0),
    '3. 데이터':          (800, 2, 0),
    '4. 파이프라인 개요':   (600, 2, 1),
    '5. 활성 예측 모델 비교': (1600, 3, 1),
    '6. 도킹 설정과 검증':  (1600, 4, 2),
    '7. 스크리닝 결과':     (1400, 3, 2),
    '8. 최종 후보 구조':    (1400, 3, 2),
    '9. 탐색 범위':        (1000, 3, 1),
    '10. 한계와 재현성':    (1900, 0, 0),
    '11. 참고문헌':        (250, 1, 0),
}
TOTAL_CAPS = (11250, 24, 9)

CAPTION = re.compile(r'^(표|그림)\s*\d+\.')

doc = Document(path)

print(f"파일   : {path}")
print(f"단락 수: {len(doc.paragraphs)}")
print(f"표 수  : {len(doc.tables)}")
print(f"그림 수: {len(doc.inline_shapes)}")

# 섹션별 본문자·표·그림. 캡션과 제목은 본문자에서 뺀다 (지시문 1단계)
sec = None
chars, n_tab, n_fig = {}, {}, {}
order = []
for p in doc.paragraphs:
    t = p.text.strip()
    if p.style.name.startswith('Heading'):
        sec = t
        if sec not in chars:
            order.append(sec)
            chars[sec], n_tab[sec], n_fig[sec] = 0, 0, 0
        continue
    if not t or sec is None:
        continue
    m = CAPTION.match(t)
    if m:
        if m.group(1) == '표':
            n_tab[sec] += 1
        else:
            n_fig[sec] += 1
        continue
    chars[sec] += len(t)

print("\n=== 섹션별 분량 ===")
print(f"{'섹션':<22}{'본문자':>7}{'상한':>7}{'표':>4}{'상한':>5}{'그림':>5}{'상한':>5}  판정")
over = []
for s in order:
    cc, ct, cf = CAPS.get(s, (0, 0, 0))
    bad = []
    if cc and chars[s] > cc:
        bad.append(f"본문자 {chars[s] - cc}자 초과")
    if n_tab[s] > ct:
        bad.append(f"표 {n_tab[s] - ct}개 초과")
    if n_fig[s] > cf:
        bad.append(f"그림 {n_fig[s] - cf}장 초과")
    if bad:
        over.append((s, ', '.join(bad)))
    print(f"{s:<22}{chars[s]:>7}{cc:>7}{n_tab[s]:>4}{ct:>5}{n_fig[s]:>5}{cf:>5}  "
          f"{'초과' if bad else 'OK'}")

tot = (sum(chars.values()), sum(n_tab.values()), sum(n_fig.values()))
for i, (name, unit) in enumerate([('본문자', '자'), ('표', '개'), ('그림', '장')]):
    j = '초과' if tot[i] > TOTAL_CAPS[i] else 'OK'
    print(f"합계 {name:<4}: {tot[i]:>6}{unit} / 상한 {TOTAL_CAPS[i]}{unit}  {j}")
    if tot[i] > TOTAL_CAPS[i]:
        over.append(('합계', f"{name} {tot[i] - TOTAL_CAPS[i]}{unit} 초과"))

# 표·그림 번호가 끊기지 않는지
nums = {'표': [], '그림': []}
for p in doc.paragraphs:
    m = CAPTION.match(p.text.strip())
    if m:
        nums[m.group(1)].append(int(re.search(r'\d+', p.text).group()))
for k, v in nums.items():
    gap = [i for i in range(1, len(v) + 1) if i not in v]
    print(f"{k} 번호: 1~{max(v) if v else 0} 중 {len(v)}개"
          f"{' — 빠진 번호 ' + str(gap) if gap else ' — 연속'}")
    if gap:
        over.append((f'{k} 번호', f'빠진 번호 {gap}'))

# §1 검산 수치는 00_counts.csv 에서 읽는다. print 문에 박지 않는다
print("\n=== §1 검산 수치 (experiment/00_counts.csv) ===")
counts_path = os.path.join(ROOT, 'experiment', '00_counts.csv')
if not os.path.exists(counts_path):
    print("[중단] 00_counts.csv 가 없다.")
    over.append(('00_counts.csv', '파일 없음'))
else:
    with open(counts_path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            n = row['n']
            print(f"  {row['step']}단계 {row['stage']}: "
                  f"{int(n):,}" if n.isdigit() else f"  {row['step']}단계 {row['stage']}: {n}")

print("\n=== 판정 ===")
if over:
    for s, why in over:
        print(f"[초과] {s}: {why}")
    print("\n저장하지 말고 줄여 다시 쓴다. 줄이는 순서는 05_report_prompt.md 4단계에 있다.")
    sys.exit(1)

print("[통과] 섹션·합계 상한을 모두 지켰다.")
print("쪽수는 여기서 세지 않는다. powershell -File scripts/count_pages.ps1 report/final.docx")
sys.exit(0)
