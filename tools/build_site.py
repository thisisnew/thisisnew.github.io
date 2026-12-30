#!/usr/bin/env python3
"""배포용 _site 를 만든다. posts/ 원본은 고치지 않고 복사본에만 공통 요소를 넣는다.

사용법: python tools/build_site.py [--out _site]
"""
import argparse
import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://thisisnew.github.io'
STATIC = ['assets', 'posts', 'learning']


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


def head_tags(page, text):
    tags = []
    if not re.search(r'<meta name="description"', text):
        tags.append(f'<meta name="description" content="{esc(page["description"])}">')
    if not re.search(r'<link rel="canonical"', text):
        tags.append(f'<link rel="canonical" href="{page["url"]}">')
    return tags


def insert_head(text, tags):
    """</head> 를 생략한 글도 있어 그때는 <body> 앞에 넣는다."""
    marker = '</head>' if '</head>' in text else '<body'
    if marker not in text:
        raise SystemExit('head 끝을 찾을 수 없습니다.')
    return text.replace(marker, ''.join(tags) + marker, 1)


def render(page, text):
    text = insert_head(text, head_tags(page, text))
    return text


def build(out):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in STATIC:
        shutil.copytree(ROOT / name, out / name)
    index = (ROOT / 'index.html').read_text(encoding='utf-8')
    cards = read_cards(index)
    sources = ['index.html', *sorted(str(p.relative_to(ROOT)) for d in ('posts', 'learning') for p in (ROOT / d).rglob('*.html'))]
    unlisted = [s for s in sources if s.startswith('posts/') and s not in cards]
    if unlisted:
        raise SystemExit(f'홈 목록에 없는 글: {unlisted}')
    pages = []
    for path in sources:
        text = (ROOT / path).read_text(encoding='utf-8')
        title = re.sub(r'\s*\|\s*thisisnew$', '', find(r'<title>(.*?)</title>', text), flags=re.I)
        description = find(r'<meta name="description" content="([^"]*)"', text) or cards.get(path, {}).get('summary') or title
        page = {'path': path, 'url': url_of(path), 'title': title, 'description': description}
        text = render(page, text)
        (out / path).write_text(text, encoding='utf-8')
        pages.append(page)
    return pages


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / '_site')
    args = parser.parse_args()
    print(f'{len(build(args.out.resolve()))} pages -> {args.out}')
