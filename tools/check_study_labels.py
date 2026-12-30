#!/usr/bin/env python3
"""Prevent the Kafka/Redis archive, article and metadata from diverging."""
import html
import json
import re
import sys
from pathlib import Path

def plain(value):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', '', value))).strip()

def one(text, pattern, label, errors):
    found=re.findall(pattern,text,flags=re.S|re.I)
    if len(found)!=1:
        errors.append(f'{label}: expected one field, got {len(found)}')
        return ''
    return plain(found[0])

def check_study_labels(root, built=False):
    root=Path(root)
    errors=[]
    index=(root/'index.html').read_text(encoding='utf-8')
    cards={}
    for m in re.finditer(r'<a class="post"([^>]*)>(.*?)</a>', index,re.S):
        href=re.search(r'href="(posts/(kafka|redis)-study-(\d\d)\.html)"',m[1])
        if not href:continue
        path=href[1]
        if path in cards:
            errors.append(f'{path}: duplicate archive card')
        cards[path]=(one(m[2],r'<h3>(.*?)</h3>',path+' card title',errors),
                     one(m[2],r'<p>(.*?)</p>',path+' card description',errors))
    expected={f'posts/{series}-study-{n:02}.html' for series,ns in [('kafka',range(1,36)),('redis',range(31))] for n in ns}
    if set(cards)!=expected:errors.append(f'missing or extra Kafka/Redis cards: {sorted(expected.symmetric_difference(cards))}')
    for path in sorted(expected&set(cards)):
        raw=(root/path).read_text(encoding='utf-8')
        card_title,card_desc=cards[path]
        h1=one(raw,r'<h1(?:\s[^>]*)?>(.*?)</h1>',path+' article title',errors)
        tab=one(raw,r'<title>(.*?)</title>',path+' browser title',errors)
        meta=one(raw,r'<meta name="description" content="([^"]*)"',path+' description',errors)
        if not h1 or card_title!=h1:errors.append(f'{path}: archive/article title mismatch')
        series,number=re.search(r'(kafka|redis)-study-(\d\d)',path).groups()
        expected_title=f'{series.capitalize()} {number} · {h1} | thisisnew'
        if tab!=expected_title:errors.append(f'{path}: browser title differs from article')
        if not meta or card_desc!=meta:errors.append(f'{path}: archive/article description mismatch')
        if built:
            expected_og=tab.removesuffix(' | thisisnew')
            og_title=one(raw,r'<meta property="og:title" content="([^"]*)"',path+' og:title',errors)
            og_desc=one(raw,r'<meta property="og:description" content="([^"]*)"',path+' og:description',errors)
            if og_title!=expected_og or og_desc!=meta:errors.append(f'{path}: sharing metadata differs')
            try:
                ld=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',raw,re.S).group(1))
                if plain(ld.get('headline',''))!=expected_og or plain(ld.get('description',''))!=meta:
                    errors.append(f'{path}: SEO structured data differs')
            except (AttributeError,ValueError):
                errors.append(f'{path}: missing/invalid structured metadata')
    if not errors: print(f'PASS: {len(cards)} Kafka/Redis archive, article and title/description fields agree'+(' incl. sharing/SEO metadata' if built else ''))
    return errors

if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
    errs=check_study_labels(root,built='--built' in sys.argv)
    if errs: print('\n'.join(errs))
    sys.exit(bool(errs))
