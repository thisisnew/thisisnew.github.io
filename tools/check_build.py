#!/usr/bin/env python3
"""build_site.py 결과를 확인한다: python tools/check_build.py [_site]"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from check_study_labels import check_study_labels

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://thisisnew.github.io'
out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / '_site').resolve()
errors = check_study_labels(out, built=True)
pages = sorted(out.rglob('*.html'))
sources = [ROOT / 'index.html', ROOT / 'about.html', *(ROOT / 'posts').rglob('*.html'), *(ROOT / 'learning').rglob('*.html')]
if len(pages) != len(sources):
    errors.append(f'페이지 수가 다름: 원본 {len(sources)}, 결과 {len(pages)}')

for page in pages:
    path = str(page.relative_to(out))
    text = page.read_text(encoding='utf-8')
    url = f'{SITE}/{path.removesuffix("index.html")}'
    is_post = path.startswith('posts/')

    def once(label, pattern):
        found = re.findall(pattern, text)
        if len(found) != 1:
            errors.append(f'{path}: {label} {len(found)}개')
        return found[0] if found else ''

    if not once('description', r'<meta name="description" content="([^"]*)"'):
        errors.append(f'{path}: description 이 비어 있음')
    if once('canonical', r'<link rel="canonical" href="([^"]*)"') != url:
        errors.append(f'{path}: canonical 주소가 다름')
    unversioned = re.findall(r'(?:href|src)="(/assets/[^"?]+\.(?:css|js))"', text)
    if unversioned:
        errors.append(f'{path}: 버전이 없는 주소 {unversioned}')
    if is_post or path == 'about.html':
        once('이동 막대', r'<header class="site-bar">')
    if is_post:
        once('작성일', r'<p class="post-dates"><time datetime="(\d{4}-\d\d-\d\d)">')
    if once('og:url', r'<meta property="og:url" content="([^"]*)"') != url:
        errors.append(f'{path}: og:url 주소가 다름')
    for name in ('og:title', 'og:description', 'og:image'):
        once(name, rf'<meta property="{name}" content="([^"]+)"')
    if is_post:
        data = json.loads(once('JSON-LD', r'(?s)<script type="application/ld\+json">(.*?)</script>') or '{}')
        if not all(data.get(k) for k in ('headline', 'datePublished', 'dateModified', 'author')):
            errors.append(f'{path}: JSON-LD 항목이 빠짐')

cards = re.findall(r'<div class="date">[^<]* · \d{4}\.\d\d\.\d\d</div>', (out / 'index.html').read_text(encoding='utf-8'))
if len(cards) != sum(1 for p in pages if p.parent.name == 'posts'):
    errors.append(f'홈 카드 작성일 {len(cards)}개')

for name in ('favicon.ico', 'assets/favicon.svg', 'assets/apple-touch-icon.png', 'assets/og-default.png'):
    if not (out / name).is_file():
        errors.append(f'{name} 없음')

locs = [e.text for e in ET.parse(out / 'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
if len(set(locs)) != len(pages):
    errors.append(f'sitemap 주소 {len(set(locs))}개')
for loc in locs:
    target = out / loc.removeprefix(SITE + '/')
    if not (target / 'index.html' if target.is_dir() else target).is_file():
        errors.append(f'sitemap 에 없는 페이지: {loc}')
if not ET.parse(out / 'rss.xml').findall('./channel/item'):
    errors.append('RSS 글이 없음')
if f'Sitemap: {SITE}/sitemap.xml' not in (out / 'robots.txt').read_text(encoding='utf-8'):
    errors.append('robots.txt 에 sitemap 주소 없음')

print('\n'.join(errors) if errors else f'PASS: {len(pages)} pages')
sys.exit(bool(errors))
