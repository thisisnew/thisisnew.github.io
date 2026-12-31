#!/usr/bin/env python3
"""Guard the site's concrete technical quantity style (서버 3대, 레코드 2개).
Ordinals, idiomatic singular expressions such as 한 번에, and program code are
intentionally not spelling errors. This is a conservative editorial check, not
a Korean grammar or semantic validator.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SINGLE = r'한'
MULTI = r'열(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉)?|스무|스물|다섯|여섯|일곱|여덟|아홉|서른|마흔|쉰|예순|일흔|여든|아흔|한두|두세|서너|두|세|네|백|천'
UNITS = r'개월|시간|바이트|비트|대|개|건|명|초|분|주|달|년|배|행|열|장|페이지|칸|쌍'
MORE = r'가지|종류|단계|번|곳|줄|군데|구역|영역|구간|세트'
SUFFIX = set('''가 이 를 을 의 는 은 에 에서 에서는 에도 에서만 에만 에는 에게 에게만 로 으로 로만 으로만 로는 와 과 도 만 씩 씩을 씩이 씩입니다 씩이라면 마다 당 까지 까지는 부터 부터는 이나 나 이라도 라도 쯤 정도 다 이다 입니다 예요 이에요 이고 인 일 이며 이면 면 라면 라면요 이라면 이니까 니까 이므로 라서 라는 이라는 라고 이라고 이든 든 인데 이지만 지만 인지 인가요 인가 일까 일까요 여야 이어야 여도 이어도 뿐인 뿐이라면 뿐이므로 뿐이고 뿐이니 뿐이어도 뿐일 뿐이면 뿐이다 뿐입니다 만으로 만이 만이라도 간 짜리 분을 이었다 였다 였다고 였다는 였을 처럼 이상 이하 미만 초과 중 이내'''.split())
SUFFIX.add('')
NATIVE = re.compile(r'(?<![가-힣A-Za-z0-9_])(?:(?:'+SINGLE+r')[ \t]+(?:'+UNITS+r')|(?:'+MULTI+r')[ \t]+(?:'+UNITS+'|'+MORE+r'))(?P<tail>[가-힣]*)')
SPACED = re.compile(r'(?<![\w.:])\d+(?:,\d{3})*(?:\.\d+)?(?:~\d+)?[ \t]+(?:'+UNITS+'|'+MORE+r')(?P<tail>[가-힣]*)')

class Prose(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.matches = []
    def inspect(self, text):
        for pattern in (NATIVE, SPACED):
            for m in pattern.finditer(text):
                if m['tail'] in SUFFIX:
                    self.matches.append(m[0])
    def handle_starttag(self, tag, attrs):
        if tag in ('pre','code','script','style','svg'):
            self.skip += 1
        elif tag == 'meta':
            a = dict(attrs)
            if a.get('name') == 'description' or a.get('property') in ('og:title','og:description'):
                self.inspect(a.get('content',''))
    def handle_endtag(self, tag):
        if tag in ('pre','code','script','style','svg'):
            self.skip -= 1
    def handle_data(self, data):
        if not self.skip:
            self.inspect(data)

def check_number_style(root):
    root = Path(root)
    failures = []
    paths = [root/'index.html', *sorted((root/'posts').glob('*.html'))]
    for p in paths:
        parser = Prose()
        parser.feed(p.read_text(encoding='utf-8'))
        for match in parser.matches:
            failures.append(f'{p.relative_to(root)}: numeric style: {match}')
    if not failures:
        print(f'PASS: numeric quantity style, {len(paths)-1} posts and archive')
    return failures

if __name__ == '__main__':
    errors = check_number_style(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1])
    if errors:
        print('\n'.join(errors))
    sys.exit(bool(errors))
