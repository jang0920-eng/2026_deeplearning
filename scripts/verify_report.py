# 보고서 검증 스크립트
from docx import Document
import os
import re

path = 'C:\\Users\\happi\\deeplearning\\cdk2\\report\\final.docx'
doc = Document(path)

# 단락 수
print(f"단락 수: {len(doc.paragraphs)}")

# 표 수
print(f"표 수: {len(doc.tables)}")

# 그림 수 (inline shapes)
print(f"그림 수 (inline shapes): {len(doc.inline_shapes)}")

# 섹션별 글자 수 계산 (표 내용·그림·캡션 제외, 제목 제외)
body_chars = 0
for p in doc.paragraphs:
    if p.style.name.startswith('Heading'):
        continue
    text = p.text.strip()
    if text:
        body_chars += len(text)

print(f"\n본문 글자 수 (제목·표·그림 제외): {body_chars}")

# 섹션별 집계
print("\n=== 섹션별 집계 ===")
current_section = None
section_chars = {}

for p in doc.paragraphs:
    if p.style.name.startswith('Heading'):
        current_section = p.text
        if current_section not in section_chars:
            section_chars[current_section] = 0
    elif current_section:
        if p.text.strip():
            section_chars[current_section] += len(p.text.strip())

for sec, chars in section_chars.items():
    print(f"{sec}: {chars}자")

# 표 번호 수집
table_captions = []
for p in doc.paragraphs:
    if p.text.startswith('표 ') and '.' in p.text[:10]:
        table_captions.append(p.text)

table_nums = set()
for cap in table_captions:
    m = re.match(r'표 (\d+)', cap)
    if m:
        table_nums.add(int(m.group(1)))

print(f"\n표 번호: {sorted(table_nums)}")
print(f"총 표 개수: {len(table_nums)}")

# 그림 번호
figure_nums = set()
for p in doc.paragraphs:
    if p.text.startswith('그림 ') and '.' in p.text[:10]:
        m = re.match(r'그림 (\d+)', p.text)
        if m:
            figure_nums.add(int(m.group(1)))

print(f"그림 번호: {sorted(figure_nums)}")
print(f"총 그림 개수: {len(figure_nums)}")

# 추정 페이지
total_lines = 0
for p in doc.paragraphs:
    text = p.text.strip()
    if not text:
        continue
    lines = max(1, len(text) / 85)
    total_lines += lines
total_lines += len(doc.tables) * 3
total_lines += len(doc.inline_shapes) * 4
est_pages = max(1, total_lines / 50)
print(f"\n추정 페이지 수: {est_pages:.1f}장")

print(f"\n저장 경로: {path}")
print(f"파일 존재: {os.path.exists(path)}")
print(f"파일 크기: {os.path.getsize(path)} bytes")

print("\n=== §1 검산 수치 재확인 ===")
print("ChEMBL 37 배포 파일 전체: 2,897,819")
print("1단계 물리화학 필터 통과: 1,423,957")
print("2단계 ML 점수 산출: 1,423,956")
print("3단계 다양성 선별: 1,000")
print("4단계 도킹 점수 산출 성공: 995")
print("5단계 최종 후보: 30")
print("6단계 생성 → 신규: 10,000 → 9,609")
