"""Reconciliação diária. Linhas do cadastro da ANTT não são tarifas."""
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
import json

CATALOGO = 'https://dados.antt.gov.br/api/3/action/package_show?id=praca-de-pedagio'
BASELINE = Path(__file__).with_name('referencia_antt.json')
CAMPOS = 'concessionaria praca_de_pedagio uf rodovia km_m sentido latitude longitude situacao data_da_inativacao tipo_de_pista'.split()


def chave(item):
    values = [str(item[k]).strip() for k in CAMPOS]
    if not all(values[:5]) or not (-35<float(values[6])<6 and -75<float(values[7])<-32):
        raise ValueError('cadastro ANTT inválido')
    return tuple(values)


def comparar(ref, linhas):
    if len(linhas)<100:
        raise ValueError('cadastro ANTT incompleto')
    old=Counter(tuple(row[:-1]) for row in ref)
    new=Counter(chave(x) for x in linhas)
    extras=list((new-old).elements())
    faltas=list((old-new).elements())
    return {'linhas':len(linhas),'divergencias':len(extras)+len(faltas),
            'novos_ou_alterados':extras,'ausentes_ou_anteriores':faltas}


def conferir(download):
    data=json.loads(download(CATALOGO))['result']
    url, = {r['url'] for r in data['resources'] if r['format'].lower()=='json'}
    link=urlparse(url)
    if link.scheme!='https' or link.netloc!='dados.antt.gov.br' or not link.path.startswith('/dataset/'):
        raise ValueError('origem do cadastro ANTT alterada')
    result=comparar(json.loads(BASELINE.read_bytes()),json.loads(download(url))['praca-de-pedagio'])
    result['url']=url
    return result
