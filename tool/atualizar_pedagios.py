"""Atualiza a base de referência com tabelas públicas, sem dependências externas."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import tempfile
import time
import unicodedata
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'assets' / 'gates.json'
SOURCES = ROOT / 'tool' / 'fontes.json'
REPORT = ROOT / 'build' / 'pedagios' / 'ultima.json'


def norm(s):
    return ' '.join(unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().split())


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.row = self.cell = None
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.depth = 1
            self.tables.append([])
            self.row = self.cell = None
        if self.depth != 1:
            return
        if tag == 'tr':
            self.row = []
            self.tables[-1].append(self.row)
        elif tag in ('td', 'th') and self.row is not None:
            self.cell = []
            self.row.append(self.cell)

    def handle_data(self, text):
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag in ('td', 'th', 'tr'):
            self.cell = None
        if tag == 'table':
            self.depth = max(0, self.depth - 1)


def cents(value):
    value = value.replace('r$', '').replace(' ', '').strip()
    if value in ('-', '', '--'):
        return None
    if not re.fullmatch(r'\d{1,4},\d\d', value):
        raise ValueError('formato monetário inesperado')
    amount = int(value.replace(',', ''))
    if amount <= 0:
        raise ValueError('preço não positivo')
    return amount


def parse(content, kind):
    """Retorna cabeçalhos e colunas por categoria comercial, já em centavos."""
    parser = Tables()
    parser.feed(content)
    for table in parser.tables:
        rows = [[norm(''.join(cell)) for cell in row] for row in table]
        if kind == 'eixo':
            # A primeira tabela é a vigente. As seguintes são históricas.
            if not rows or 'eixo comercial' not in rows[0]:
                continue
            if rows[0][4]!='eixo comercial' or len(rows)!=9:
                raise ValueError('conferir posição da coluna comercial')
            labels, cols = [], []
            for r in rows[1:]:
                if len(r)!=7 or not r[4].startswith('r$'):
                    raise ValueError('conferir preço por eixo')
                labels.append(' '.join(r[:3]+[r[6]]))
                amount=cents(r[4])
                cols.append({str(n):n*amount for n in range(2,10)})
            return ' | '.join(labels), cols
        head, rates = [], {}
        for row in rows:
            if kind == 'antt' and 'dupla' in row:
                pos = row.index('dupla')
                if pos < 2 or 'caminh' not in ' '.join(row[:pos]):
                    continue
                axis, values = row[pos-1], row[pos+2:]
            elif kind == 'estadual' and len(row) >= 4 and 'caminh' in row[1] and 'caminhonete' not in row[1] and 'camionete' not in row[1]:
                match = re.search(r'\b([2-9]) eixos?', row[1])
                axis = match[1] if match else row[2]
                values = row[3:]
            else:
                if not rates and not any('r$' in s and re.search(r'\d,\d', s) for s in row):
                    head.extend(s for s in row if s and not re.fullmatch(r'\d+,\d{2}', s))
                continue
            if axis.isdigit() and int(axis)>9:
                continue
            if not re.fullmatch('[2-9]', axis) or axis in rates:
                raise ValueError('categoria ambígua')
            while values and not values[-1]:
                values = values[:-1]
            rates[axis] = [cents(v) for v in values]
        if not rates:
            continue
        if not all(str(n) in rates for n in range(2, 7)):
            raise ValueError('faltam categorias de caminhão')
        width = len(rates['6'])
        if not width or any(len(v) != width for v in rates.values()):
            raise ValueError('quantidade de colunas diverge')
        cols = [{n: v[i] for n, v in rates.items() if v[i] is not None} for i in range(width)]
        for col in cols:
            if not col or '6' not in col or any(abs(v*6-int(n)*col['6']) > 300 for n,v in col.items()):
                raise ValueError('categoria incompatível com 6 eixos')
        return ' | '.join(head)[:800], cols
    raise ValueError('tabela comercial ausente')


def download(url, binary=False):
    if not url.startswith('https://'):
        raise ValueError('use HTTPS')
    req = urllib.request.Request(url, headers={'User-Agent': 'RotaFrete/0.3 (consulta de tarifas publicas)'})
    with urllib.request.urlopen(req, timeout=14) as resp:
        if not resp.url.startswith('https://') or resp.status != 200:
            raise ValueError('resposta inesperada')
        data = resp.read(4_000_001)
    if len(data) > 4_000_000:
        raise ValueError('página muito grande')
    if binary:
        return data
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode('latin1')


def watch_eixo(refs, fetch=None):
    # A concessionária publica PNGs. Detecta troca de URL ou de conteúdo
    # sem atribuir ao caminhão o valor de outra linha por erro de OCR.
    if fetch is None:
        fetch = download
    page = fetch('https://eixosp.com.br/tarifas/')
    changed = []

    def check(item):
        if item['url'] not in page:
            return item['id']
        try:
            data = fetch(item['url'], binary=True)
            if hashlib.sha256(data).hexdigest() == item['sha256']:
                return None
        except Exception:
            pass
        return item['id']

    with ThreadPoolExecutor(max_workers=2) as pool:
        changed.extend(i for i in pool.map(check, refs) if i is not None)
    return changed


def extract(src, content):
    head, cols = parse(content, src['kind'])
    if head != src['header'] or len(cols) != src['width']:
        raise ValueError('cabeçalho ou ordem de praças alterada')
    result = {}
    for key, indexes in src['map'].items():
        matrix = [cols[i] for i in indexes]
        if key in result or not matrix:
            raise ValueError('praça ambígua')
        result[key] = matrix
    return result


def stage(src, by_id, content, today, initial=False):
    """Validação por fonte inteira antes de publicar qualquer linha."""
    proposed = {}
    for key, matrix in extract(src, content).items():
        row = by_id[key].copy()
        info = dict(row[12])
        old = info.get('rates')
        if not initial:
            if not old or len(matrix) != len(old):
                raise ValueError('matriz inesperada')
            for before, after in zip(old, matrix):
                if before.keys() != after.keys():
                    raise ValueError('categorias alteradas')
                if any(abs(after[n]-v) > 0.25*v for n,v in before.items()):
                    raise ValueError('variação acima de 25% para revisão')
        # Reutiliza a proporcionalidade apenas nas tabelas federais lineares.
        base = matrix[0]['6'] // 6
        linear = src['kind'] in ('antt','eixo') and all(v == base*int(n) for n,v in matrix[0].items())
        row[7] = base if linear else None
        row[9] = src['url']
        info.update(rates=matrix, checked=today, automatic=True)
        row[12] = info
        proposed[key] = row
    return proposed


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w', encoding='utf-8') as fp:
            tmp = Path(fp.name)
            json.dump(obj, fp, ensure_ascii=False, separators=(',', ':'))
        os.replace(tmp, path)
    finally:
        if tmp and tmp.exists():
            tmp.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--auto', action='store_true', help='ignora se conferido nas últimas 24 horas')
    parser.add_argument('--simular', action='store_true', help='consulta sem gravar')
    args = parser.parse_args()
    if args.auto and REPORT.exists() and 0 <= time.time()-REPORT.stat().st_mtime < 86400:
        return 0
    today = date.today().isoformat()
    before = BASE.read_bytes()
    rows = json.loads(before)
    by_id = {r[0]: r for r in rows}
    sources = json.loads(SOURCES.read_text(encoding='utf8'))
    ids = [key for src in sources for key in src['map']]
    if len(ids) != len(set(ids)) or not set(ids) <= by_id.keys() or len(by_id) != len(rows):
        raise ValueError('IDs repetidos ou ausentes na configuração')
    print('Consultando tabelas públicas de pedágio...', flush=True)
    report = {'date':today,'ok':0,'points':0,'errors':{},'changes':[]}

    def collect(src):
        try:
            return stage(src,by_id,download(src['url']),today), None
        except Exception as err:
            return {}, str(err)[:160]

    with ThreadPoolExecutor(max_workers=3) as pool:
        for src, (updates, err) in zip(sources, pool.map(collect, sources)):
            if err:
                report['errors'][src['name']] = err
                print('Mantida a referência anterior -', src['name'], err)
                continue
            for key, new in updates.items():
                old = by_id[key][12]['rates']
                if old != new[12]['rates']:
                    report['changes'].append([key, old, new[12]['rates']])
            by_id.update(updates)
            report['ok'] += 1
            report['points'] += len(updates)
    if report['ok']:
        try:
            refs = json.loads((SOURCES.parent/'eixo_sp.json').read_bytes())
            pending = watch_eixo(refs)
            report['images_checked'] = len(refs)-len(pending)
            if pending:
                raise ValueError('conferir imagens ' + ', '.join(f'P{i}' for i in pending))
            print('Eixo SP - 21 tabelas em imagem sem alteração.')
        except Exception as err:
            report['errors']['Eixo SP'] = str(err)[:180]
            print('Eixo SP - mantida a referência anterior. Revisar:', err)
    print(report['ok'], 'fontes conferidas,',report['points'],'locais,',len(report['changes']),'reajustes,',len(report['errors']),'pendências.')
    if not args.simular:
        if BASE.read_bytes() != before:
            raise RuntimeError('Base alterada durante a consulta. Tente de novo.')
        if report['ok']:
            if report['changes']:
                save(REPORT.parent / 'anterior.json', rows)
            save(BASE, list(by_id.values()))
        save(REPORT, report)
        if report['changes']:
            save(REPORT.parent / ('reajustes-' + str(time.time_ns()) + '.json'),report)
    return 2 if report['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
