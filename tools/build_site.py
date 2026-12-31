#!/usr/bin/env python3
"""배포용 _site 를 만든다. posts/ 원본은 고치지 않고 복사본에만 공통 요소를 넣는다.

사용법: python tools/build_site.py [--out _site]
"""
import argparse
import collections
import datetime
import hashlib
import html
import json
import re
import shutil
import subprocess
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://thisisnew.github.io'
SITE_NAME = 'THISISNEW 개발 블로그'
AUTHOR = '김동현'
OG_IMAGE = SITE + '/assets/og-default.png'
STATIC = ['assets', 'posts', 'learning']
TOP_PAGES = ['about.html']
RSS_LIMIT = 30
KST = datetime.timezone(datetime.timedelta(hours=9))
# 이전 판과 본문 단어가 이보다 적게 겹치면 '크게 바뀐 글'로 보고 수정일을 표시한다.
REVISED_BELOW = 0.8


def esc(text):
    return html.escape(text, quote=True)


def plain(fragment):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', fragment))).strip()


def find(pattern, text):
    match = re.search(pattern, text, re.S | re.I)
    return html.unescape(match[1]).strip() if match else ''


def url_of(path):
    path = path.removesuffix('index.html')
    return f'{SITE}/{path}'


def read_cards(index):
    """홈 목록 카드에서 글 순서와 소개 문구를 읽는다."""
    cards = {}
    for attrs, body in re.findall(r'<a class="post"([^>]*)>(.*?)</a>', index, re.S):
        href = find(r'href="([^"]+)"', attrs)
        cards[href] = {'summary': plain(find(r'<p>(.*?)</p>', body))}
    return cards


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, check=True).stdout.decode()


def read_words(blobs):
    """글의 여러 판을 Git 에서 한 번에 읽어 본문 단어 수를 센다."""
    result = subprocess.run(['git', 'cat-file', '--batch'], cwd=ROOT, input='\n'.join(blobs).encode(), capture_output=True, check=True).stdout
    counts, position = {}, 0
    for blob in blobs:
        end = result.index(b'\n', position)
        size = int(result[position:end].split()[2])
        text = result[end + 1:end + 1 + size].decode()
        position = end + size + 2
        text = re.sub(r'(?s)<(style|script|head)\b.*?</\1>', '', text)
        counts[blob] = collections.Counter(html.unescape(re.sub(r'<[^>]+>', ' ', text)).split())
    return counts


def read_dates():
    """Git 기록에서 글마다 (처음 올린 시각, 마지막으로 크게 바뀐 시각)을 구한다."""
    if git('rev-parse', '--is-shallow-repository').strip() == 'true':
        raise SystemExit('작성일을 구하려면 전체 Git 기록이 필요합니다(checkout fetch-depth: 0).')
    history = collections.defaultdict(list)
    log = git('log', '--reverse', '--format=C %aI', '--raw', '--no-abbrev', '--no-renames', '--', 'posts', 'learning', *TOP_PAGES)
    when = None
    for line in log.splitlines():
        if line.startswith('C '):
            when = datetime.datetime.fromisoformat(line[2:]).astimezone(KST)
        elif line.startswith(':') and line.endswith('.html'):
            meta, path = line.split('\t')
            if (ROOT / path).exists() and meta.split()[4] != 'D':
                history[path].append((when, meta.split()[3]))
    words = read_words(sorted({blob for versions in history.values() for _, blob in versions}))
    dates = {}
    for path, versions in history.items():
        published = revised = versions[0][0]
        before = words[versions[0][1]]
        for when, blob in versions[1:]:
            after = words[blob]
            total = sum(before.values()) + sum(after.values())
            if 2 * sum((before & after).values()) < REVISED_BELOW * total:
                revised = when
            before = after
        dates[path] = (published, revised)
    return dates


def dot(when):
    return when.strftime('%Y.%m.%d')


def date_line(published, revised):
    line = f'<p class="post-dates"><time datetime="{published.date()}">{dot(published)}</time> 작성'
    if revised.date() != published.date():
        line += f' · <time datetime="{revised.date()}">{dot(revised)}</time> 수정'
    return line + '</p>'


def social_tags(page):
    """카카오톡·슬랙 미리보기와 검색 결과에 쓰이는 정보."""
    is_post = page['path'].startswith('posts/')
    properties = {
        'og:type': 'article' if is_post else 'website', 'og:site_name': SITE_NAME, 'og:locale': 'ko_KR',
        'og:title': page['title'], 'og:description': page['description'], 'og:url': page['url'],
        'og:image': OG_IMAGE, 'og:image:width': '1200', 'og:image:height': '630',
    }
    data = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE_NAME, 'url': SITE + '/',
            'inLanguage': 'ko', 'author': {'@type': 'Person', 'name': AUTHOR, 'url': 'https://github.com/thisisnew'}}
    if is_post:
        published, revised = page['published'].isoformat(), page['revised'].isoformat()
        properties |= {'article:published_time': published, 'article:modified_time': revised}
        data |= {'@type': 'BlogPosting', 'headline': page['title'], 'description': page['description'],
                 'url': page['url'], 'mainEntityOfPage': page['url'], 'image': OG_IMAGE,
                 'datePublished': published, 'dateModified': revised}
        del data['name']
    if page['path'] == 'about.html':
        data = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': page['url'], 'inLanguage': 'ko',
                'mainEntity': data['author'] | {'jobTitle': '백엔드 엔지니어'}}
    tags = [f'<meta property="{key}" content="{esc(value)}">' for key, value in properties.items()]
    tags.append('<meta name="twitter:card" content="summary_large_image">')
    if is_post or page['path'] in ('index.html', 'about.html'):
        body = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
        tags.append(f'<script type="application/ld+json">{body}</script>')
    return tags


def head_tags(page, text):
    tags = []
    if not re.search(r'<meta name="description"', text):
        tags.append(f'<meta name="description" content="{esc(page["description"])}">')
    if not re.search(r'<link rel="canonical"', text):
        tags.append(f'<link rel="canonical" href="{page["url"]}">')
    tags += ['<link rel="icon" href="/favicon.ico" sizes="32x32">',
             '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">',
             '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">']
    tags += social_tags(page)
    tags.append(f'<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="/rss.xml">')
    if page['path'] == 'index.html':
        return tags
    tags += ['<meta name="theme-color" content="#fefeff">', FONT]
    if page['path'].startswith('posts/'):
        tags += [CODE_FONT, '<script src="/assets/post.js" defer></script>']
    # 소개 페이지는 about.css 가 맡고, 글 스타일은 글마다 다른 스타일보다 뒤에 읽혀야 한다.
    if page['path'] != 'about.html':
        tags.append('<link rel="stylesheet" href="/assets/post-common.css">')
    if has_site_bar(page):
        tags.append('<link rel="stylesheet" href="/assets/site-bar.css">')
    return tags


def has_site_bar(page):
    return page['path'] != 'index.html'


def insert_head(text, tags):
    """</head> 를 생략한 글도 있어 그때는 <body> 앞에 넣는다."""
    marker = '</head>' if '</head>' in text else '<body'
    if marker not in text:
        raise SystemExit('head 끝을 찾을 수 없습니다.')
    return text.replace(marker, ''.join(tags) + marker, 1)


# 글꼴을 받는 동안 화면과 스크립트가 멈추지 않도록 media 를 나중에 바꾼다.
FONT = """<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" media="print" onload="this.media='all'">"""
CODE_FONT = """<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource-variable/jetbrains-mono@5/index.css" media="print" onload="this.media='all'">"""

SERIES = {'kafka': 'Kafka', 'mysql': 'MySQL', 'jvm': 'JVM / Java', 'aws': 'AWS / SAA', 'redis': 'Redis', 'system-design': 'System Design',
          'sre': 'SRE', 'douglas': 'DOUGLAS 개발기', 'project': 'DOUGLE 개발기', 'suite': 'INBOUND-AI-SUITE 개발기',
          'inbound': '입고 도메인', 'inventory': '재고 도메인', 'purchase': '발주 도메인'}
BACK = '<svg class="icon" aria-hidden="true"><use href="/assets/icons.svg#back"/></svg>'


def site_bar(page):
    """홈이 아닌 페이지 맨 위에 붙는 이동 막대."""
    current = ' aria-current="page"' if page['path'] == 'about.html' else ''
    return ('<header class="site-bar"><a class="site-bar-brand" href="/" aria-label="THISISNEW">'
            '<svg class="site-bar-mark" viewBox="0 0 20 20" aria-hidden="true"><use href="/assets/icons.svg#mark"/></svg>'
            '<svg class="site-bar-name" viewBox="0 0 65 7" aria-hidden="true"><use href="/assets/icons.svg#wordmark"/></svg></a>'
            '<form class="site-bar-search" action="/#archive" role="search"><svg class="icon" aria-hidden="true"><use href="/assets/icons.svg#search"/></svg>'
            '<input type="search" name="q" autocomplete="off" enterkeyhint="search" placeholder="글 검색" aria-label="글 검색" required></form>'
            '<nav class="site-bar-links" aria-label="사이트 메뉴"><a href="/?category=all#archive">목록</a>'
            f'<a href="/about.html"{current}>소개</a>'
            '<a class="site-bar-icon" href="https://github.com/thisisnew" aria-label="GitHub">'
            '<svg class="icon" aria-hidden="true"><use href="/assets/icons.svg#github"/></svg></a></nav></header>')


def version_assets(text):
    """CSS·JS·SVG 주소에 내용 해시를 붙여, 배포한 뒤 예전 파일이 화면에 남지 않게 한다."""
    def add(match):
        file = ROOT / match[2].lstrip('/')
        if not file.is_file():
            raise SystemExit(f'없는 파일을 가리킵니다: {match[2]}')
        return f'{match[1]}{match[2]}?v={hashlib.sha256(file.read_bytes()).hexdigest()[:8]}{match[3] or ""}"'
    return re.sub(r'((?:href|src)=")(/assets/[^"?#]+\.(?:css|js|svg))(?:\?[^"#]*)?(#[^"]*)?"', add, text)


def unify_top(page, text):
    """글마다 다른 맨 위 링크를 '연재 목록 + 학습 지도' 한 줄로 맞춘다."""
    series = find(r'<body[^>]*\sdata-series="([^"]+)"', text)
    if not series:
        series = find(r'^posts/(.+)-study-\d+\.html$', page['path'])
        text = re.sub(r'<body', f'<body data-series="{series}"', text, count=1)
    top = re.search(r'(?s)(<main[^>]*>)((?:\s|·|<a\s[^>]*>[^<]*</a>)*)', text)
    if series not in SERIES or not top:
        raise SystemExit(f'글 맨 위 구조가 다릅니다: {page["path"]}')
    guide = find(r'href="(/posts/[^"]+-00\.html)"', top[2])
    links = f'<a class="series-home" href="/?category={series}#archive">{BACK}{SERIES[series]} 목록</a>'
    if guide and guide != f'/{page["path"]}':
        links += f'<a href="{guide}">학습 지도</a>'
    rest = re.sub(r'^<p>(?=[^<]*</p>\s*<h1)', '<p class="meta">', text[top.end():])
    return f'{text[:top.start()]}{top[1]}<div class="post-nav">{links}</div>{rest}'


def render(page, text):
    text = insert_head(text, head_tags(page, text))
    if page['path'] == 'index.html':
        return text
    if page['path'].startswith('posts/'):
        text = unify_top(page, text)
        text = re.sub(r'(?=<h1[\s>])', lambda _: date_line(page['published'], page['revised']), text, count=1)
    if has_site_bar(page):
        text = re.sub(r'<body[^>]*>', lambda match: match[0] + site_bar(page), text, count=1)
    return text


def date_cards(text, dates):
    """홈 목록 카드에 작성일을 붙인다."""
    def add(match):
        published = dates[find(r'href="([^"]+)"', match[0])][0]
        return re.sub(r'(<div class="date">[^<]*)', lambda m: f'{m[1]} · {dot(published)}', match[0], count=1)
    return re.sub(r'(?s)<a class="post".*?</a>', add, text)


def write_sitemap(out, pages):
    rows = ''.join(f'<url><loc>{esc(p["url"])}</loc><lastmod>{p["revised"].date()}</lastmod></url>\n' for p in pages)
    (out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n', encoding='utf-8')
    (out / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')


def write_rss(out, pages):
    posts = [p for p in pages if p['path'].startswith('posts/')]
    posts.sort(key=lambda p: (p['published'], p['path']), reverse=True)
    items = ''.join(
        f'<item><title>{esc(p["title"])}</title><link>{p["url"]}</link><guid>{p["url"]}</guid>'
        f'<pubDate>{format_datetime(p["published"])}</pubDate><description>{esc(p["description"])}</description></item>\n'
        for p in posts[:RSS_LIMIT])
    (out / 'rss.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
        f'<title>{SITE_NAME}</title><link>{SITE}/</link><description>백엔드 엔지니어 김동현의 기술 기록</description>'
        f'<language>ko</language><atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>\n'
        f'{items}</channel></rss>\n', encoding='utf-8')


def build(out):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in STATIC:
        shutil.copytree(ROOT / name, out / name)
    shutil.copy(ROOT / 'assets/favicon.ico', out / 'favicon.ico')
    index = (ROOT / 'index.html').read_text(encoding='utf-8')
    cards = read_cards(index)
    dates = read_dates()
    sources = ['index.html', *TOP_PAGES, *sorted(str(p.relative_to(ROOT)) for d in ('posts', 'learning') for p in (ROOT / d).rglob('*.html'))]
    unlisted = [s for s in sources if s.startswith('posts/') and s not in cards]
    if unlisted:
        raise SystemExit(f'홈 목록에 없는 글: {unlisted}')
    undated = [s for s in sources if s != 'index.html' and s not in dates]
    if undated:
        raise SystemExit(f'아직 커밋되지 않아 작성일이 없는 글: {undated}')
    latest = max(published for path, (published, _) in dates.items() if path not in TOP_PAGES)
    pages = []
    for path in sources:
        text = (ROOT / path).read_text(encoding='utf-8')
        title = re.sub(r'\s*\|\s*thisisnew$', '', find(r'<title>(.*?)</title>', text), flags=re.I)
        description = find(r'<meta name="description" content="([^"]*)"', text) or cards.get(path, {}).get('summary') or title
        page = {'path': path, 'url': url_of(path), 'title': title, 'description': description}
        page['published'], page['revised'] = dates.get(path, (latest, latest))
        text = render(page, text)
        if path == 'index.html':
            text = date_cards(text, dates)
        (out / path).write_text(version_assets(text), encoding='utf-8')
        pages.append(page)
    write_sitemap(out, pages)
    write_rss(out, pages)
    return pages


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / '_site')
    args = parser.parse_args()
    print(f'{len(build(args.out.resolve()))} pages -> {args.out}')
