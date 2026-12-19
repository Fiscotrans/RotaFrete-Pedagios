"""Vigiar tabelas em imagem cuja mudança ainda requer leitura assistida."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
from urllib.parse import urlsplit


def check_images(refs,download):
    def check(item):
        name,src=item
        try:
            page=download(src['page'])
            for url,expected in src['files'].items():
                if url not in page and urlsplit(url).path not in page:
                    raise ValueError('imagem substituída')
                if sha256(download(url,binary=True)).hexdigest()!=expected:
                    raise ValueError('tabela alterada')
            return name,None
        except Exception as err:
            return name,str(err)[:120]
    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(pool.map(check,refs.items()))


def monitor(report,download):
    refs=json.loads(Path(__file__).with_name('imagens.json').read_bytes())
    result=check_images(refs,download)
    report['images_checked']=sum(len(refs[k]['files']) for k,v in result.items() if not v)
    for name,msg in result.items():
        if msg:
            report['errors']['Imagem • '+name]=msg
            print('Revisar imagem',name,msg)
