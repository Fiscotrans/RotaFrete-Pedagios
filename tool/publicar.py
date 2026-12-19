"""Gera um arquivo autocontido. Publicação interrompida se a coleta falhar em maioria."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import re
from urllib.parse import urlparse
from atualizar_pedagios import BASE, ROOT, REPORT, SOURCES, save

OUT = ROOT / 'v1.json'


def valid(rows):
    ids = set()
    if type(rows) is not list or not 390 <= len(rows) <= 12000:
        raise ValueError('número de locais inesperado')
    for r in rows:
        if len(r)!=13 or r[0] in ids or not all(isinstance(r[i],str) for i in (0,1,2,3,4,8,9,10)):
            raise ValueError('identificador ou formato inválido')
        ids.add(r[0])
        if not (-35 < r[5] < 6 and -75 < r[6] < -32 and 2 <= r[11] <= 9):
            raise ValueError('localização ou eixos fora da faixa')
        u=urlparse(r[9])
        if u.scheme != 'https' or not u.hostname or u.username or u.password:
            raise ValueError('fonte inválida')
        if r[7] is not None and (type(r[7])!=int or not 0 < r[7] <= 200000):
            raise ValueError('tarifa por eixo inválida')
        matrices=r[12].get('rates',[])
        if len(matrices)>2 or (len(matrices)==2 and r[12].get('period') not in ['weekend','rio']):
            raise ValueError('faixa horária incompleta')
        for table in matrices:
            if '6' not in table or not all(re.fullmatch('[2-9]',n) and type(v)==int and 0<v<=1800000 for n,v in table.items()):
                raise ValueError('matriz inválida')
    if sum(bool(r[7] or r[12].get('rates')) for r in rows)<320:
        raise ValueError('perda de preços')
    return ids


def publish():
    stats=json.loads(REPORT.read_bytes())
    sources=json.loads(SOURCES.read_bytes())
    if stats['ok']*2 <= len(sources):
        raise ValueError('muitas fontes indisponíveis, mantida a última publicação')
    rows=json.loads(BASE.read_bytes())
    ids=valid(rows)
    raw=json.dumps(rows,separators=(',',':'),ensure_ascii=False)
    if OUT.exists():
        prev=json.loads(OUT.read_bytes())
        removed=valid(json.loads(prev['payload']))-ids
        if len(removed)>10:
            raise ValueError('revisar remoção em lote')
    ts=int(datetime.now(timezone.utc).timestamp())
    status={'format':1,'revision':ts,'count':len(rows),
            'priced':sum(bool(r[7] or r[12].get('rates')) for r in rows),
            'freeFlow':sum(bool(r[12].get('flow')) for r in rows),
            'checkedSources':stats['ok'],'pending':len(stats['errors']),
            'automatic':sum(bool(r[12].get('automatic')) for r in rows),
            'review':sum(bool(r[12].get('review')) for r in rows),
            'checkedImages':stats.get('images_checked',0),
            'anttRows':stats.get('cadastro',{}).get('linhas'),
            'anttChanges':stats.get('cadastro',{}).get('divergencias'),
            'sha256':sha256(raw.encode()).hexdigest()}
    save(OUT,dict(status,payload=raw))
    print(status)
    summary=os.getenv('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary,'a',encoding='utf8') as f:
            print('## Pedágios do Brasil',file=f)
            print(f"{len(rows)} locais · {stats['ok']} tabelas conferidas · {len(stats['changes'])} alterações",file=f)
            cad=stats.get('cadastro',{})
            print(f"ANTT · {cad.get('linhas','indisponível')} linhas · {cad.get('divergencias','—')} diferenças. Imagens verificadas · {status['checkedImages']}",file=f)
            for field in ('novos_ou_alterados','ausentes_ou_anteriores'):
                for row in cad.get(field,[])[:30]:
                    print('- '+field+' · '+re.sub(r'[^\w .,/-]', ' ', ' '.join(row[:6]))[:180],file=f)
            for name in stats['errors']:
                print('- Conferir fonte mantida com o último valor válido — '+name,file=f)


if __name__=='__main__':
    publish()
