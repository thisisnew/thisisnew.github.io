#!/usr/bin/env python3
"""build_site.py 결과를 확인한다: python tools/check_build.py [_site]"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://thisisnew.github.io'
out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / '_site').resolve()
errors = []
pages = sorted(out.rglob('*.html'))
sources = [ROOT / 'index.html', *(ROOT / 'posts').rglob('*.html'), *(ROOT / 'learning').rglob('*.html')]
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
    if is_post:
        once('작성일', r'<p class="post-dates"><time datetime="(\d{4}-\d\d-\d\d)">')

cards = re.findall(r'<div class="date">[^<]* · \d{4}\.\d\d\.\d\d</div>', (out / 'index.html').read_text(encoding='utf-8'))
if len(cards) != sum(1 for p in pages if p.parent.name == 'posts'):
    errors.append(f'홈 카드 작성일 {len(cards)}개')

print('\n'.join(errors) if errors else f'PASS: {len(pages)} pages')
sys.exit(bool(errors))
