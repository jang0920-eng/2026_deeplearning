# -*- coding: utf-8 -*-
import docx, re, sys, io, zipfile
docx_path = 'report/final.docx'
d = docx.Document(docx_path)
paras = list(d.paragraphs)
texts = [p.text.strip() for p in paras]
out = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def log(msg): out.write(msg + '\n')

title_idx={}; seen=set()
for i,t in enumerate(texts):
    m=re.match(r'^(\d+)\.\s', t)
    if m:
        num=int(m.group(1))
        if num not in seen and 1<=num<=11:
            title_idx[num]=i; seen.add(num)
order=sorted(title_idx)
def body_range(k):
    nxt=None
    for n in order:
        if n>k: nxt=n; break
    e=title_idx[nxt] if nxt else len(texts)
    return (title_idx[k]+1, e)
def is_body(t):
    return (t and not re.match(r'^\d+\.\s', t)
            and not re.match(r'^\d+\.\d+', t)
            and not re.match(r'^그림\s+\d+\.', t)
            and not re.match(r'^표\s+\d+\.', t))
def set_text(i,new):
    if texts[i]!=new:
        paras[i].text=new
        texts[i]=new

s9,e9 = body_range(9)
for i in range(s9,e9):
    t = texts[i]
    if not is_body(t): continue
    cur = t
    # 첫째 문단 짧게
    if cur == '첫째, 3단계 sphere exclusion 다양성 선별(10,000→1,000, 유사체 제외 2,556개)로 기존 ChEMBL 집합 안에서 범위를 넓혔다. 결과: Murcko 골격 775종(점수 상위 1,000개면 426종), 집합 내 최근접 유사도 평균 0.526(점수 상위 1,000개는 0.788) — 같은 도킹 시간(약 16시간)으로 1.8배 넓은 화학 공간을 봤다(표 14, 그림 6).':
        set_text(i, '첫째, 3단계 sphere exclusion 다양성 선별(10,000→1,000, 유사체 제외 2,556개)로 기존 ChEMBL 집합 안에서 범위를 넓혔다. 결과: 골격 775종(점수 상위 1,000개면 426종), 최근접 유사도 평균 0.526(점수 상위 1,000개는 0.788) — 같은 도킹 시간으로 1.8배 넓은 화학 공간을 봤다(표 14, 그림 6).')
    # 둘째 문단 짧게
    elif cur == '둘째, 6단계 REINVENT 생성(10,000→신규 9,609)으로 기존 집합 밖에 분자를 만들었다. 2단계 비교 계열(지문·트랜스포머·그래프)에 RNN(LSTM)이 더해져 4계열이 된다(표 17).':
        set_text(i, '둘째, 6단계 REINVENT 생성(10,000→신규 9,609)으로 기존 집합 밖에 분자를 만들었다. 2단계 비교 계열에 RNN(LSTM)이 더해져 4계열이 된다(표 17).')
    # 재학습 문단: 텐서 문장 제거
    elif cur == 'REINVENT4 패키지는 설치하지 않았다(추가 설치 0개). 체크포인트는 제한 Unpickler로 읽고 텐서는 storage에서 torch.frombuffer로 직접 만든다. load_state_dict(strict=True) 통과로 구조를 확인했다(표 17).':
        set_text(i, 'REINVENT4 패키지는 설치하지 않았다(추가 설치 0개). 체크포인트는 제한 Unpickler로 읽고 텐서는 storage에서 torch.frombuffer로 직접 만든다.')
    # 생성 설정 문단: 판정 기준 문장 제거
    elif cur == '생성 설정: 생성 10,000개, temperature 1.0, seed 20261117, 최대 256 token(표 18). 판정 기준(유효율 ≥ 85%, 중복 정확 일치 제거, 1·2단계 코드 재사용, 도킹 후보 50개)은 결과 보기 전에 정했다.':
        set_text(i, '생성 설정: 생성 10,000개, temperature 1.0, seed 20261117, 최대 256 token(표 18).')
    # 정확 일치 문단: 후반부 제거
    elif cur == '정확 일치 제거: 도킹 996개 0, CDK2 활성 데이터 0, 142만 라이브러리 242개(2.46%). prior가 ChEMBL 25로 학습했고 라이브러리도 ChEMBL에서 왔으므로, 생성 분자 일부는 학습 분자의 재생성이다(표 18).':
        set_text(i, '정확 일치 제거: 도킹 996개 0, 활성 데이터 0, 142만 라이브러리 242개(2.46%). prior가 ChEMBL 25로 학습했고 라이브러리도 ChEMBL에서 왔으므로, 생성 분자 일부는 학습 분자의 재생성이다(표 18).')
    # 가장 중요 문단: 3단계 선별 최저점 문장 제거
    elif cur == '가장 중요한 결과: 생성 분자 ML 점수 중앙값(0.342)이 3단계 선별 1,000개(0.806)보다 낮다(표 19). 3단계 선별 최저점 0.7600에 도달한 생성 분자는 5,581개 중 1개(0.02%)뿐이다.':
        set_text(i, '가장 중요한 결과: 생성 분자 ML 점수 중앙값(0.342)이 3단계 선별 1,000개(0.806)보다 낮다(표 19).')
    # 생성 도킹 문단: vina_top 문장 + 비교 시간 문장 제거
    elif cur == '생성 분자 50개 도킹(2026-11-23, Colab T4, 표 20): 48개 성공, 2개 실패(G010·G037). 4단계와 같은 GNINA 설정·같은 박스로 비교(3,558초). vina_top 중앙값 −8.20 vs ChEMBL 995개 −8.66(0.46 kcal/mol 낮다).':
        set_text(i, '생성 분자 50개 도킹(2026-11-23, Colab T4, 표 20): 48개 성공, 2개 실패(G010·G037).')
    # 재사용 문단 짧게
    elif cur == '생성 분자에도 1단계(07_physchem_filter.py)·2단계(08_ml_screen.py)를 기준을 바꾸지 않고 그대로 재사용해 비교 가능하게 했다(재학습·재튜닝 없음).':
        set_text(i, '생성 분자에도 1·2단계 코드를 기준 변경 없이 그대로 재사용해 비교 가능하게 했다(재학습·재튜닝 없음).')

d.save(docx_path)
def recount():
    ti2={}; seen2=set()
    for i,t in enumerate(texts):
        m=re.match(r'^(\d+)\.\s', t)
        if m:
            num=int(m.group(1))
            if num not in seen2 and 1<=num<=11:
                ti2[num]=i; seen2.add(num)
    o2=sorted(ti2)
    def br2(k):
        nxt=None
        for n in o2:
            if n>k: nxt=n; break
        e=ti2[nxt] if nxt else len(texts)
        return (ti2[k]+1, e)
    tot=0; sec={}
    for k in o2:
        s,e=br2(k)
        b=sum(len(texts[i].replace(' ','').replace('\n','')) for i in range(s,e) if is_body(texts[i]))
        sec[k]=b; tot+=b
    dx=zipfile.ZipFile(docx_path).read('word/document.xml').decode('utf-8')
    log('재계산 합계: %d / 상한 11250' % tot)
    for k in sorted(sec):
        bm={1:600,2:1400,3:800,4:600,5:1600,6:1600,7:1400,8:1400,9:1000,10:900,11:250}[k]
        log('  %d: %d / %d [%s]' % (k, sec[k], bm, '초과' if sec[k]>bm else 'OK'))
    log('표 개수(document.tables): %d' % len(d.tables))
    log('그림 임베드: %d' % len(re.findall(r'r:embed', dx)))
recount()
