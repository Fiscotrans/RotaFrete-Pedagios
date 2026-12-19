"""Leitura conservadora dos quadros RGB da Eixo SP, sem executar conteúdo remoto."""
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib
from concurrent.futures import ThreadPoolExecutor

def pixels(data):
    # Apenas o modelo publicado, com dimensões e descompressão limitadas.
    if data[:8]!=b'\x89PNG\r\n\x1a\n' or data[12:16]!=b'IHDR':
        raise ValueError('arquivo não é PNG')
    w,h,b,c,comp,filt,interlace=struct.unpack('>IIBBBBB',data[16:29])
    if (w,b,c,comp,filt,interlace)!=(331,8,2,0,0,0) or h not in (382,383):
        raise ValueError('dimensões ou paleta alteradas')
    i=8
    packed=bytearray()
    while i<len(data):
        n=int.from_bytes(data[i:i+4],'big')
        chunk=data[i+4:i+8+n]
        if zlib.crc32(chunk)!=int.from_bytes(data[i+8+n:i+12+n],'big'):
            raise ValueError('PNG corrompido')
        if chunk[:4]==b'IDAT':
            packed.extend(chunk[4:])
        i+=12+n
        if chunk[:4]==b'IEND':
            break
    width=w*3
    dec=zlib.decompressobj()
    raw=dec.decompress(packed,(width+1)*h+1)
    if not dec.eof or len(raw)!=(width+1)*h:
        raise ValueError('quadro incompleto')
    rows=[]
    prev=bytes(width)
    for y in range(h):
        pos=y*(width+1)
        method=raw[pos]
        if method>4:
            raise ValueError('filtro inválido')
        row=bytearray(raw[pos+1:pos+1+width])
        if method:
            for x in range(width):
                a=row[x-3] if x>=3 else 0
                b=prev[x]
                c=prev[x-3] if x>=3 else 0
                if method==4:
                    pa,pb,pc=abs(b-c),abs(a-c),abs(a+b-2*c)
                    value=a if pa<=pb and pa<=pc else b if pb<=pc else c
                else:
                    value=a if method==1 else b if method==2 else (a+b)//2
                row[x]=(row[x]+value)&255
        rows.append(row)
        prev=row
    return rows


def identity(rows):
    # Cabeçalho, etiqueta da praça e texto de todas as categorias.
    return hashlib.sha256(b''.join(rows[:100])+b''.join(r[:450] for r in rows[100:])).hexdigest()


def cells(rows,n):
    y=205+(n-2)*20
    # Cinco posições de dígitos da coluna manual e separador decimal.
    for start,end in [(189,196),(196,203),(203,210),(210,214),(214,221),(221,228)]:
        tile=b''.join(r[(start+1)*3:(end-1)*3] for r in rows[y:y+15])
        yield hashlib.sha256(tile).hexdigest()[:24]


def decode(data,ref,digits):
    rows=pixels(data)
    if identity(rows)!=ref['layout']:
        raise ValueError('praça ou layout diferente')
    prices={}
    for n in range(2,10):
        field=''.join(digits.get(h,'?') for h in cells(rows,n))
        if not re.fullmatch(r' {0,2}[1-9]\d{0,2},\d\d',field):
            raise ValueError('dígitos desconhecidos')
        prices[str(n)]=int(field.replace(',',''))
    if any(abs(6*v-int(k)*prices['6'])>100 for k,v in prices.items()):
        raise ValueError('proporção comercial divergente')
    return prices


def eixo(page,download):
    folder=Path(__file__).parent
    refs=json.loads((folder/'eixo_sp.json').read_bytes())
    digits=json.loads((folder/'digitos.json').read_bytes())
    def load(ref):
        pattern=r'src="(https://eixosp\.com\.br/wp-content/uploads/\d{4}/\d{2}/P'+str(ref['id'])+r'-[\w-]+\.png)"'
        url,=set(re.findall(pattern,page))
        return decode(download(url,binary=True),ref,digits)
    with ThreadPoolExecutor(max_workers=2) as pool:
        return 'Eixo SP P1-P21',list(pool.map(load,refs))
