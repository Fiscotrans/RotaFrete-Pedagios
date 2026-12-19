"""Lê a referência da ANTT e as tabelas do anexo da Portaria SUROC."""
from datetime import date, datetime, timedelta, timezone
import html
import json
from pathlib import Path
import re
from urllib.parse import urlparse, parse_qs
from urllib.request import Request, urlopen

FILE = Path(__file__).resolve().parents[1] / 'pisos.json'
INDEX = 'https://www.gov.br/antt/pt-br/assuntos/cargas/politica-nacional-de-pisos-minimos-de-frete/indicador-do-oleo-diesel-s10'
AXLES = [2, 3, 4, 5, 6, 7, 9]
NAMES = ['Granel sólido', 'Granel líquido', 'Frigorificada', 'Contêiner',
         'Carga geral', 'Neogranel', 'Perig. sólido', 'Perig. líquido',
         'Perig. frigorif.', 'Perig. contêiner', 'Perig. geral', 'Pressurizada']
OFFICIAL = ['Granel sólido', 'Granel líquido', 'Frigorificada ou aquecida',
            'Conteinerizada', 'Carga geral', 'Neogranel', 'Perigosa (granel sólido)',
            'Perigosa (granel líquido)', 'Perigosa (frigorificada ou aquecida)',
            'Perigosa (conteinerizada)', 'Perigosa (carga geral)', 'Carga granel pressurizada']


def require(condition, text):
    if not condition:
        raise ValueError(text)


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0 (Fiscotrans; tarifas publicas)'}), timeout=30) as res:
        require(urlparse(res.url).scheme == 'https' and urlparse(res.url).hostname == urlparse(url).hostname,
                'Redirecionamento fora da origem')
        data = res.read(3000000)
        return data.decode(res.headers.get_content_charset() or 'utf-8')


def text(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', s)).split())


def reference(s):
    found = set()
    for url, label in re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', s, re.S | re.I):
        match = re.search(r'portaria suroc n[°º.]?\s*(\d+).*?(\d{4})', text(label), re.I)
        u = urlparse(html.unescape(url))
        if match and u.hostname == 'anttlegis.antt.gov.br':
            p = parse_qs(u.query)
            require(int((p.get('num_ato') or p.get('numeroAto'))[0]) == int(match[1])
                    and (p.get('vlr_ano') or p.get('valorAno'))[0] == match[2], 'Referência inconsistente')
            found.add((int(match[1]), int(match[2])))
    require(len(found) == 1, 'Conferir indicação de portaria pela ANTT')
    return found.pop()


def parse_rows(s):
    result = {}
    for group in re.split(r'TABELA\s+([ABCD])\s*[-–]', s)[1:]:
        if group in ('A','B','C','D'):
            letter = group
            continue
        data = []
        rows = re.findall(r'<tr\b.*?</tr>', group, re.S | re.I)
        require('2 3 4 5 6 7 9' in text(' '.join(rows[:3])), 'Eixos alterados')
        def cells(line):
            return [text(x) for x in re.findall(r'<td\b.*?</td>', line, re.I | re.S)]
        for i, row in enumerate(rows):
            if '(CCD)' not in text(row):
                continue
            a, b = cells(row), cells(rows[i+1])
            require('(CC)' in text(rows[i+1]) and len(a) >= 10 and len(b) >= 9, 'Par CCD/CC incompleto')
            name = NAMES[[v.lower() for v in OFFICIAL].index(a[-10].lower())]
            for e, x, y in zip(AXLES, a[-7:], b[-7:]):
                if not x and not y:
                    continue
                require(re.fullmatch(r'\d+,\d{4}', x) and re.fullmatch(r'(?:\d{1,3}\.)?\d+,\d{2}', y), 'Precisão alterada')
                ccd, cc = float(x.replace(',', '.')), float(y.replace('.', '').replace(',', '.'))
                require(0 < ccd < 100 and 0 < cc < 10000, 'Coeficiente fora dos limites')
                data.append([letter, name, e, ccd, cc])
        require(data and result.get(letter, data) == data, 'Anexos distintos ou incompletos')
        result[letter] = data
    rows = [row for letter in 'ABCD' for row in result[letter]]
    require(len(rows) == len({tuple(r[:3]) for r in rows}) == 272, 'Matriz alterada')
    return rows


def edition(s, number, year):
    visible = text(s)
    require(re.search(fr'PORTARIA SUROC Nº {number}, DE [^,]{{1,38}}?{year}',visible), 'Ato inesperado')
    publication = datetime.strptime(re.search(r'D\.O\.U\.,\s*(\d\d/\d\d/\d{4})', visible)[1], '%d/%m/%Y').date()
    if 'entra em vigor no dia seguinte ao de sua publicação' in visible:
        start = publication + timedelta(days=1)
    elif 'entra em vigor na data de sua publicação' in visible:
        start = publication
    else:
        raise ValueError('Conferir vigência')
    require(start.year in (year, year+1), 'Ano incompatível')
    return {'number': number, 'year':year, 'start':start.isoformat(), 'rows':parse_rows(s)}


def merge(old, new, today):
    versions = old['versions']
    if versions:
        last = versions[-1]
        require(new['start'] >= last['start'], 'Regressão de vigência')
        if new['start'] == last['start']:
            require(new == last, 'Alteração retroativa requer revisão')
        else:
            before = {tuple(r[:3]):r[3:] for r in last['rows']}
            for r in new['rows']:
                for x,y in zip(before[tuple(r[:3])],r[3:]):
                    require(.70 < y/x < 1.30, 'Variação excepcional exige conferência')
    if not versions or new != versions[-1]:
        versions.append(new)
    return {'schema': 1, 'checked':today.isoformat(), 'versions':versions[-8:]}


if __name__ == '__main__':
    n, year = reference(fetch(INDEX))
    url = ('https://anttlegis.antt.gov.br/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=9230&cod_modulo=623'
           f'&numeroAto={n:08}&orgao=SUROC%2FANTT%2FMT&seqAto=000&tipo=POR&valorAno={year}')
    new = edition(fetch(url), n, year)
    old = json.loads(FILE.read_text('utf8')) if FILE.exists() else {'versions': []}
    feed = merge(old, new, datetime.now(timezone(timedelta(hours=-3))).date())
    print('SUROC', n, year, new['start'], len(new['rows']), 'pares')
    FILE.write_text(json.dumps(feed, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf8')
