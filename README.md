# thisisnew engineering blog

Static GitHub Pages blog with the original PIXEL QUEST skin.
Kafka lessons remain at `posts/kafka-study-01.html` through `kafka-study-35.html`.

The 2026-10-19 revision uses Apache Kafka 4.3 documentation and pins runnable
Kafka examples to 4.3.1 / Java 21. Each lesson contains topic-specific flow,
analogy, internals, operational decisions, constructed failure scenarios,
experiments, executable Java/Spring source, and expandable interview answers.
The 2026-12-30 rewrite replaces every Kafka lesson body with a coherent, example-led lesson. Prior detailed topics and interview answers remain folded; repeated setup, foundations, commit boundary, JDBC, and six shared Java code variants are consolidated in `learning/kafka/course-reference.html`. The new exercises distinguish expected output, simulated examples, and actual CI coverage.

- `learning/verification.html`: verification scope and results
- `learning/source-manifest.json`: 83 retrieved official pages and SHA-256 hashes
- `learning/lesson-audit.json`: per-lesson source and content metadata
- `learning/site-checks.json`: static links, anchors, sections and Q&A checks
- `learning/browser-checks.json`: historical desktop/mobile and answer controls
- `learning/kafka/course-reference.html`: one shared setup and common examples
- `tools/check_kafka_course.cjs`: current Kafka desktop/mobile reading and navigation checks in CI
- `examples/kafka-lab`: pinned Maven project, tests and isolated real-broker lab

```bash
python tools/verify_site.py
cd examples/kafka-lab
mvn test
# Separate isolated broker, not a production cluster:
# docker run --rm --name kafka-study -p 127.0.0.1:9092:9092 apache/kafka:4.3.1
mvn exec:java -Dexec.mainClass=study.Lab
mvn test -Dkafka.it=true
```

The opt-in Spring integration test creates `study.spring.input` and deliberately
fails if it already exists. It deletes only the topic it successfully creates.
The JDBC sample compiles but MySQL transaction/concurrency testing is separate.
Single-broker smoke tests do not prove RF=3 durability, KRaft quorum failure,
TLS/SASL/ACL, tiered storage plugins or MM2 disaster recovery.

`tools/revise_kafka.py` assembles the labelled additions from authored notes,
source files and common modules. It belongs to the previous revision; do not rerun it against the current canonical `posts/kafka-study-NN.html` files, as it can reintroduce the repeated blocks. Edit the published lesson HTML and the common reference directly. Source manifest and verification records are separate records
of retrieval/testing, not inferred from text length.

GitHub Actions checks static content, compiles examples, tests topology and offset
boundaries, runs Kafka 4.3.1 + Spring integration and the new CourseBrokerTest / CourseStreamsTest learning checks, then deploys static pages only.

## JVM 학습 연재

- 학습 안내: https://thisisnew.github.io/posts/jvm-study-00.html
- 01~16편: Java SE 21 사양과 HotSpot JDK 21 구현을 구분한 한국어 해설
- 원고: `content/jvm/*.md` (첫 문단은 JSON 메타데이터)
- 실습: `examples/jvm/01` ~ `16`, 외부 의존성 없는 Java 예제
- `npm ci && npm run build:jvm`: HTML·실습 코드·메인 목록 재생성
- `python3 scripts/check-jvm.py`: 페이지·목차·내부 링크·문답 검사
- `JAVA_HOME=/path/to/jdk-21 python3 scripts/check-jvm-java.py`: 실제 Java 21 출력과 바이트코드 검사
- 브라우저 검증: Playwright가 설치된 환경에서 `node scripts/check-jvm-browser.cjs`; 필요하면 `CHROME_PATH`로 실행 파일 지정. 자체 로컬 서버에서 모바일 390px·데스크톱 1440px, 문답 펼침·접기·키보드 조작·검색·가로 넘침을 검사합니다.
- 검증 결과: `learning/jvm-*-checks.json`. GC 타이밍처럼 결정적이지 않은 결과는 고정값으로 검증하지 않습니다.

공통 스킨 파일(`assets/pixel-quest.css`)을 참조하며 JVM 전용 보조 스타일은 `assets/jvm-study.css`에 있습니다. GitHub Pages에는 생성된 HTML을 배포하므로 방문자의 브라우저에서 Markdown 변환 도구가 필요하지 않습니다.

## AWS SAA 학습 연재

- [학습 지도](https://thisisnew.github.io/posts/aws-study-00.html): 첨부 PDF 23개에 대응하는 로드맵 1편·CORE 13편·심화 9편
- 원고: `content/aws/*.md`; 생성: `npm ci && npm run build:aws`
- 구조·내부 링크·문답·JSON: `python scripts/check-aws.py`
- 전편 데스크톱/모바일·문답·키보드·검색: `node scripts/check-aws-browser.cjs` (Playwright + Chromium 필요)
- 근거·검증 범위: `learning/aws/verification.html`
- AWS 실계정 통합·성능 테스트는 실행하지 않았으며 모든 장애·수치 예시는 학습용 가정입니다.
- 공통 스킨을 그대로 씁니다.

## Redis 학습 연재

- 학습 지도: `/posts/redis-study-00.html`, 본문 01~30편.
- 기존 상세 학습 원고: `content/redis/NN-*.md`; 첫 문단 JSON 메타데이터 `{n,title,desc}`. Java 실습 및 원자료 검증을 위해 보존합니다.
- 현재 공개 글의 읽기 본문과 접힌 심화 자료는 `posts/redis-study-NN.html`에서 편집합니다. 이전 원고 생성 도구인 `npm run build:redis`는 이 편집본을 덮어쓸 수 있으므로 일반 배포에는 실행하지 않습니다. `tools/build_site.py`가 공개 페이지의 공통 요소를 적용합니다.
- 구조 검사: `npm run check:redis && python3 tools/verify_site.py`.
- 입문 글 그림·단계별 실습 검사: `python3 scripts/check-redis-reading-lab.py --bin-dir <Redis 7.2.5 바이너리 폴더>` (로컬 전용 샘플 서버, Docker 실행과는 구별).
- 브라우저 검사: `node scripts/check-redis-browser.cjs` 및 `node tools/check_categories.cjs` (Playwright + Chromium 필요; `CHROME_PATH` 선택 가능).
- 검증 범위: `learning/redis/verification.html`. 생성·구조 검사와 실제 코드 실행·장애 검증·배포 검증은 서로 다릅니다.
- 공통 스킨을 그대로 씁니다.

## 배포본 만들기

`posts/` 원본은 고치지 않는다. 배포할 때 `tools/build_site.py` 가 `_site` 에 복사본을 만들면서 모든 글에 공통으로 필요한 요소를 넣는다. 새 글도 홈 목록에 카드를 추가하고 커밋하면 자동으로 적용된다.

```bash
python3 tools/build_site.py
python3 tools/check_build.py
python3 -m http.server 8000 -d _site
```

## 소개 페이지

`about.html`에는 이름, 하는 일, 기술, 연락처를 적는다. 홈의 사이드바와 첫 화면에서 연결하고, 스타일은 `assets/about.css`에 둔다. 공유 정보는 배포할 때 다른 페이지와 똑같이 들어간다.

## 홈의 글 구분

홈은 글을 DEV LOG, DOMAIN KNOWLEDGE, STUDY NOTES로 나누고 이 순서로 보여준다. `data-category="project"`(더글), `data-category="douglas"`(DOUGLAS), `data-category="suite"`(INBOUND-AI-SUITE) 카드는 `#experience`에, `data-category="inbound"`(입고 도메인), `data-category="inventory"`(재고 도메인), `data-category="purchase"`(발주 도메인) 카드는 `#domain`에, 나머지는 `#articles`에 둔다. 첫 화면에는 연재마다 앞 2편만 보이고 나머지는 사이드바의 연재 이름이나 "전체 글"로 연다. 새 DEV LOG나 DOMAIN KNOWLEDGE 주제를 만들면 `index.html`의 `experience`나 `domain` 목록과 사이드바 링크에 추가한다.

첫 화면에서는 STUDY NOTES를 주제 카드(`#topics`)로만 보여준다. 주제를 고르거나 검색하거나 전체 글을 누르면 글 목록을 펼친다. STUDY NOTES에 글을 추가하면 주제 카드의 편 수도 함께 고친다. 편 수가 실제 글 수와 다르면 `tools/check_categories.cjs`가 실패한다.

## 외부 자료와 라이선스

- 아이콘 `assets/icons.svg`: [Primer Octicons](https://github.com/primer/octicons), MIT
- 본문 글꼴: [Pretendard](https://github.com/orioncactus/pretendard) v1.3.9, SIL OFL 1.1
- 코드 글꼴: [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), SIL OFL 1.1
- 디자인 지침: [impeccable](https://github.com/pbakaus/impeccable), Apache 2.0 · [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines), MIT
- 첫 화면 그림, 시리즈 아이콘, 로고: 직접 제작. `python3 tools/draw_pixel_art.py`로 다시 만든다(Pillow 필요)
