#!/usr/bin/env python3
"""Prevent all 282 archive cards, article headings, and share metadata from diverging."""
import collections
import html
import json
import re
import sys
from pathlib import Path

COUNTS={'sre':44,'kafka':35,'redis':31,'system-design':26,'aws':23,'jvm':17,'mysql':12,'douglas':6,'project':6,'suite':3,'inbound':23,'inventory':29,'purchase':27}
def plain(value):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', '', value))).strip()

def one(text, pattern, label, errors):
    found=re.findall(pattern,text,flags=re.S|re.I)
    if len(found)!=1:
        errors.append(f'{label}: expected one field, got {len(found)}')
        return ''
    return plain(found[0])

def check_study_labels(root,built=False):
    root=Path(root); errors=[]; cards={}; categories=collections.Counter()
    index=(root/'index.html').read_text(encoding='utf-8')
    for m in re.finditer(r'<a class="post"([^>]*)>(.*?)</a>',index,re.S):
        path=one(m[1],r'href="([^"]*)"', 'archive path', errors)
        category=one(m[1],r'data-category="([^"]*)"',path+' category',errors)
        if not path.startswith('posts/') or not path.endswith('.html'):
            errors.append(f'{path}: invalid archive path');continue
        if path in cards:errors.append(f'{path}: duplicate archive card')
        categories[category]+=1
        cards[path]=(one(m[2],r'<h3>(.*?)</h3>',path+' card title',errors),one(m[2],r'<p>(.*?)</p>',path+' card summary',errors))
    expected={str(p.relative_to(root)) for p in (root/'posts').glob('*.html')}
    if set(cards)!=expected:errors.append(f'missing or extra archive cards: {sorted(expected.symmetric_difference(cards))}')
    if dict(categories)!=COUNTS:errors.append(f'category counts differ: {dict(categories)}')
    if len(cards)!=282:errors.append(f'expected 282 articles, got {len(cards)}')
    for path in sorted(expected&set(cards)):
        raw=(root/path).read_text(encoding='utf-8')
        card_title,card_desc=cards[path]
        h1=one(raw,r'<h1(?:\s[^>]*)?>(.*?)</h1>',path+' article title',errors)
        tab=one(raw,r'<title>(.*?)</title>',path+' browser title',errors)
        meta=one(raw,r'<meta name="description" content="([^"]*)"',path+' description',errors)
        if not h1 or card_title!=h1:errors.append(f'{path}: archive/article title mismatch')
        match=re.search(r'(kafka|redis)-study-(\d\d)',path)
        if match:
            series,number=match.groups()
            if tab!=f'{series.capitalize()} {number} · {h1} | thisisnew':
                errors.append(f'{path}: browser title differs from article')
        elif not h1 or h1 not in tab:
            errors.append(f'{path}: browser title differs from article')
        if not meta or card_desc!=meta:errors.append(f'{path}: archive/article description mismatch')
        if built:
            expected_og=re.sub(r'\s*\|\s*thisisnew$','',tab,flags=re.I)
            og_title=one(raw,r'<meta property="og:title" content="([^"]*)"',path+' og:title',errors)
            og_desc=one(raw,r'<meta property="og:description" content="([^"]*)"',path+' og:description',errors)
            if og_title!=expected_og or og_desc!=meta:errors.append(f'{path}: sharing metadata differs')
            try:
                ld=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',raw,re.S).group(1))
                if plain(ld.get('headline',''))!=expected_og or plain(ld.get('description',''))!=meta:
                    errors.append(f'{path}: SEO structured data differs')
            except (AttributeError,ValueError):
                errors.append(f'{path}: missing/invalid structured metadata')
    if not errors:print(f'PASS: all {len(cards)} archive cards, article headings and title/description fields agree'+(' incl. sharing/SEO metadata' if built else ''))
    return errors

if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
    errs=check_study_labels(root,built='--built' in sys.argv)
    if errs:print('\n'.join(errs))
    sys.exit(bool(errs))
