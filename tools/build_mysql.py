#!/usr/bin/env python3
"""Build independent MySQL lessons; preserves the existing shared pixel skin."""
from pathlib import Path
import html,json,re
ROOT=Path(__file__).resolve().parents[1]
TITLES=['MySQL 입문: 서버, 연결, 트랜잭션과 SQL 실행', 'MySQL 계정과 권한: 접근 가능한 사용자와 작업 제한하기', 'InnoDB 페이지와 버퍼 풀: DB가 메모리를 사용하는 방식', 'InnoDB 로그와 커밋: redo, undo, binlog와 장애 복구', 'MySQL 트랜잭션과 MVCC: 격리 수준, 읽기 버전, 동시 갱신', 'InnoDB 잠금과 데드락: 레코드, 갭, 넥스트키', 'InnoDB B-tree 인덱스: 기본 키와 보조 인덱스', 'MySQL 복합 인덱스: 검색 범위, 정렬, 커버링', 'MySQL 옵티마이저: 통계와 조인 순서로 실행 계획 선택', 'MySQL 실행 계획 읽기: EXPLAIN과 EXPLAIN ANALYZE', 'InnoDB 데이터 압축: 테이블 압축과 페이지 압축', 'MySQL 저장 암호화와 백업: keyring, 시점 복구, 복원 검증']
DESCRIPTIONS=['애플리케이션의 SQL 요청이 MySQL과 InnoDB에서 처리되는 과정을 연결 풀과 로컬 실습으로 이해합니다.', '사용자 인증, 접속지별 계정, 역할과 최소 권한, TLS 설정을 MySQL 8.0.36 실습으로 확인합니다.', '한 행을 조회할 때 페이지 단위로 데이터를 읽는 과정과 버퍼 풀 적중률, 더티 페이지, 캐시 교체를 살펴봅니다.', '재고가 변경된 뒤 메모리와 로그, 데이터 파일에 무엇이 기록되는지와 전원 장애 후 복구할 수 있는 조건을 이해합니다.', '두 세션에서 읽고 쓰는 작업을 직접 수행하며 스냅샷, 현재 읽기, 격리 수준, 재고 갱신의 안전성을 구분합니다.', '인덱스 레코드 잠금과 범위 잠금이 걸리는 위치를 두 세션에서 관찰하고 단순 대기와 데드락을 구분합니다.', '클러스터드 인덱스에 행이 저장되는 방식과 보조 인덱스가 기본 키를 사용하는 이유, 인덱스의 쓰기 비용을 설명합니다.', '복합 인덱스의 열 순서에 따라 읽는 범위가 어떻게 변하는지와 ICP, 함수, 정렬, 페이지네이션을 실습합니다.', 'SQL을 실행하기 전에 옵티마이저가 읽을 행의 수와 비용을 추정하는 방식, 통계 오차와 조인 계획을 살펴봅니다.', '접근 방식, 예상 행 수, 실제 rows와 loops를 이용해 SQL의 작업량과 느린 구간을 조사하는 실습입니다.', '압축을 통한 저장 공간 절약과 CPU 및 쓰기 비용, 페이지 압축의 파일 할당 조건을 살펴봅니다.', '데이터 파일, 로그, 암호화 키와 백업의 관계를 살펴보고 읽기 전용 설정 조회와 격리 환경 복구 절차를 구분합니다.']
CSS='''body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;line-height:1.95}main{max-width:960px;margin:auto;padding:36px 24px 100px}h1{font-size:clamp(30px,5vw,48px);line-height:1.4}h2{margin-top:64px;line-height:1.5}p,li{font-size:17px}a{color:inherit}pre{padding:18px;line-height:1.65;overflow:auto}table{border-collapse:collapse;width:100%}td,th{padding:12px;border:1px solid #a69c80;vertical-align:top}details{border:2px solid #a69c80;margin:16px 0;padding:16px}summary{font-weight:700;cursor:pointer}details p{margin-bottom:0}.meta{font-size:13px}.lesson-nav{display:flex;flex-wrap:wrap;gap:18px;margin-top:50px}.callout{border:2px solid #a69c80;padding:18px;margin:24px 0}.series-grid{display:grid;gap:18px}.series-card{border:2px solid #a69c80;padding:20px}.series-card h2{margin:0;font-size:22px}'''
def shell(title,body,description=None):
 return '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+' | thisisnew</title><meta name="description" content="'+html.escape(description or 'MySQL 8.0과 InnoDB를 직접 SQL로 실습하는 학습 자료입니다.')+'"><style>'+CSS+'</style><link rel="stylesheet" href="/assets/pixel-quest.css"><script src="/assets/series-category.js" defer></script><link rel="stylesheet" href="/assets/study-reading.css"></head><body><main><a href="/">thisisnew / Engineering Notes</a>'+body+'</main><script src="/assets/study-tools.js"></script></body></html>'
rows=[];cards=[]
for n,title in enumerate(TITLES,1):
 body=(ROOT/f'tools/mysql-source/{n:02}.html').read_text()
 ids=iter(range(100))
 body=re.sub(r'<h2>',lambda m:f'<h2 id="section-{next(ids)}">',body)
 nav=f'<a href="/learning/mysql/">전체 12편 학습 지도</a>'
 if n>1:nav+=f'<a href="/posts/mysql-study-{n-1:02}.html">← 이전 편</a>'
 if n<12:nav+=f'<a href="/posts/mysql-study-{n+1:02}.html">다음 편 →</a>'
 intro=f'<p class="meta">MYSQL DEEP STUDY · {n:02} / 12 · 2026-10-20</p><h1>{html.escape(title)}</h1><div class="callout"><strong>실습 환경</strong><p>설명과 SQL 예제는 MySQL 8.0.36 및 InnoDB 기준입니다. 이해를 위한 수치 예시는 실제 운영 측정값이 아닙니다. DB를 처음 준비한다면 <a href="/posts/mysql-study-01.html">1편 실습 서버 준비</a>를 먼저 확인하세요.</p><p><a href="/learning/mysql/">전체 학습 지도·검증 범위</a></p></div>'
 (ROOT/f'posts/mysql-study-{n:02}.html').write_text(shell(title,intro+body+'<nav class="lesson-nav" aria-label="연재 이동">'+nav+'</nav>',DESCRIPTIONS[n-1]))
 cards.append(f'<article class="series-card"><h2><a href="/posts/mysql-study-{n:02}.html">{n:02}. {html.escape(title)}</a></h2><p>{html.escape(DESCRIPTIONS[n-1])}</p></article>')
 rows.append({'lesson':n,'title':title,'body_chars':len(re.sub('<[^>]+>','',body)),'questions':body.count('<details>'),'sources':re.findall(r'href="(https://dev.mysql.com/[^"]+)"',body)})
status='<h2>검증 범위와 재현 조건</h2><p>모든 글은 독립적으로 작성한 설명과 예제를 사용합니다. 시판 교재의 번역·전재·장별 재구성물이 아닙니다. 아래 공식 문서 링크를 각 주제의 근거로 제공합니다. 8.4·9.x 또는 MySQL 호환 제품에 동일한 동작을 자동 적용하지 마세요.</p><p>SQL 실습은 격리된 mysql_school 스키마를 사용합니다. DROP TABLE은 해당 학습 테이블만 초기화합니다. 운영 DB에서 실행하지 마세요. 실습 서버는 1편을 따라 한 번 준비하며, 여러 세션 실습은 실행 순서를 지켜야 합니다.</p><p>자동 검증은 HTML 구조·내부 링크·Q&amp;A·대표 SQL 결과·버전 충돌·커서 동률·JOIN/EXISTS 결과 차이·RR/RC·잠금·데드락·정상 재시작·논리 백업 복원을 대상으로 구성했습니다. <strong>실제 전원 차단 내구성, 운영 부하 성능, 저장장치별 페이지 압축 절감률, keyring 설치·키 회전·암호화 복원은 자동 검증 범위에 포함하지 않습니다.</strong> 해당 절에는 필요한 전제를 표시했습니다.</p><p><a href="https://github.com/thisisnew/thisisnew.github.io/actions">GitHub Actions에서 해당 커밋의 실행 결과 확인</a> · <a href="/learning/mysql-audit.json">전편 구조·출처 목록</a> · <a href="/learning/mysql-source-link-checks.json">공식 문서 링크 확인 기록</a></p>'
(ROOT/'learning/mysql/index.html').write_text(shell('MySQL을 쉽고 깊게 이해하는 12편', '<p class="meta">MYSQL LEARNING MAP</p><h1>MySQL을 쉽고 깊게<br>이해하는 12편</h1><p>MySQL 서버의 요청 처리 과정, 데이터 페이지와 인덱스 구조, 동시성 처리, 성능 개선과 복구를 각각 살펴봅니다.</p><p>처음에는 1→3→4→5→6편으로 데이터가 움직이는 원리를 잡고, 7→8→9→10편으로 성능을 이해하세요. 계정·권한은 2편, 저장 정책과 복구는 11→12편입니다. 각 편은 주제별로 따로 읽을 수 있으며 같은 로컬 실습 서버를 사용합니다.</p><div class="series-grid">'+''.join(cards)+'</div>'+status))
(ROOT/'learning/mysql-audit.json').write_text(json.dumps({'date':'2026-10-20','baseline':'MySQL 8.0.36','lessons':rows},ensure_ascii=False,indent=2))
# Only add dedicated entries; never replace biography or other series.
p=ROOT/'index.html';s=p.read_text()
start='<!-- MYSQL-SERIES-START -->';end='<!-- MYSQL-SERIES-END -->'
# Replace in place so other series retain their existing order.
links=[f'<a class="post" data-category="mysql" data-order="{n}" href="posts/mysql-study-{n:02}.html"><div class="number">M{n:02}</div><div><div class="tags">BACKEND · MYSQL DEEP STUDY · {n:02}/12</div><h3>{html.escape(t)}</h3><p>{html.escape(DESCRIPTIONS[n-1])}</p><div class="date">2026.10.20 개정 · MySQL 8.0 심화 학습</div></div></a>' for n,t in enumerate(TITLES,1)]
assert '<div id="articles">' in s
if start in s:
 s=s[:s.index(start)]+start+''.join(links)+end+s[s.index(end)+len(end):]
else:
 s=s.replace('<div id="articles">','<div id="articles">'+start+''.join(links)+end,1)
p.write_text(s)
print(json.dumps({'lessons':len(rows),'body_chars':sum(x['body_chars'] for x in rows),'questions':sum(x['questions'] for x in rows)},ensure_ascii=False))
