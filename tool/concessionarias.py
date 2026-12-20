"""Leitores específicos. Não executam scripts recebidos das concessionárias."""
from html import unescape
import re


def linear(base, last=9):
    if not 0 < base <= 200000:
        raise ValueError('tarifa unitária inválida')
    return {str(n): base*n for n in range(2,last+1)}


def motiva(page, norm):
    fields = re.findall(r'element--(\w+) " data-elementValue="([^"]*)"',page)
    blocks = []
    for k,v in fields:
        if k in ('vehicleType','type'):
            blocks.append({})
        if blocks:
            blocks[-1][k] = unescape(v)
    truck, = [b for b in blocks if b.get('vehicleType')=='Comercial']
    for n,word in enumerate('Two Three Four Five Six Seven Eight Nine'.split(),2):
        if float(truck['multiplier'+word+'Axle']) != n:
            raise ValueError('multiplicador comercial alterado')
    found = {}
    for b in blocks:
        if 'type' not in b:
            continue
        if b['type'] not in ('Toll','EletronicToll'):
            raise ValueError('tipo de praça inesperado')
        key = norm(b['title']+' '+b['street'])
        prices = []
        for name in ['priceCents','priceOnWeekendsCents']:
            if name not in b and prices:
                continue
            amount = b[name]
            if not re.fullmatch(r'\d+(?:\.0+)?',amount):
                raise ValueError('centavos inválidos')
            prices.append(linear(int(float(amount))))
        if found.setdefault(key,prices)!=prices:
            raise ValueError('preços diferentes por sentido')
    if not found:
        raise ValueError('sem praças')
    if all(len(v)==2 and v[0]==v[1] for v in found.values()):
        found={k:[v[0]] for k,v in found.items()}
    return ' | '.join(sorted(found)),[m for k in sorted(found) for m in found[k]]


def arteris(page,norm,cents,Tables):
    title = norm(re.search(r'(?s)<title>(.*?)</title>',page)[1])
    p = Tables()
    p.feed(page)
    table, = p.tables
    head = [norm(''.join(c)) for c in table[0]]
    width = len(head)
    if head[2:] not in (['valores'],['numero de eixos','pagamento manual','vias de pagamento automatico']):
        raise ValueError('conferir colunas comerciais')
    costs = {}
    for row in table[1:]:
        cells = [norm(''.join(c)) for c in row]
        if len(cells)%width:
            raise ValueError('linha incompleta')
        # Algumas páginas da Intervias juntam duas categorias em um tr.
        for i in range(0,len(cells),width):
            cat,desc,value,*extra = cells[i:i+width]
            if width==3:
                m = re.search(r'^comercial.*?([2-9]) eixos',desc)
                if not m:
                    continue
                axis = m[1]
                if cat not in (axis,'e'+axis):
                    raise ValueError('categoria comercial trocada')
            else:
                if 'caminhao' not in desc and 'eixos especiais' not in value:
                    continue
                axis = value.split()[0]
                value = extra[0]
            if axis in costs:
                raise ValueError('categoria duplicada')
            costs[axis] = cents(value)
    if set(costs)!=set('23456789') or any(not v or abs(6*v-int(n)*costs['6'])>150 for n,v in costs.items()):
        raise ValueError('tabela de eixos divergente')
    return title+' | '+' | '.join(head),[costs]


def mogiana(page, norm, cents, download):
    path, = re.findall(r'src="(/rm-dados\.js(?:\?v=[\w-]+)?)"',page)
    js = download('https://www.rotamogiana.com.br'+path)
    multipliers = re.findall(r"id: 'com(\d)', [^\n]*?mult: (\d+) ",js)
    if multipliers != [(n,n) for n in '23456'] or 'return c * mult / 100' not in js:
        raise ValueError('regra comercial alterada')
    rows = re.findall(r"id: '(\w+)', nome: 'Pedágio ([^']+)', cidade: '[^']+', sp: '(SP-\d+)', km: ([\d.]+), sentido: (\d), auto: [\d.]+, manual: (\d+\.\d\d),",js)
    labels,cols=[],[]
    view=norm(unescape(re.sub('<[^>]+>',' ',page)))
    for code,name,road,km,direction,price in rows:
        labels.append(norm(' '.join([code,name,road,km,direction])))
        price=price.replace('.',',')
        if not re.search(r'pedagio '+re.escape(norm(name))+r' rodovia [^$]{1,180}\$ [\d,]+ pista manual r\$ '+re.escape(price)+r'\b',view):
            raise ValueError('simulador e página divergem')
        cols.append(linear(cents(price),6))
    if len(cols)!=9:
        raise ValueError('verificar praças da Rota Mogiana')
    return ' | '.join(labels),cols


def extra(kind,page,norm,cents,Tables,download):
    if kind=='rotapara':
        # Ler apenas dados publicados, sem executar scripts da concessionária.
        rows = re.findall(
            r"category:\s*'Caminhão[^']*',\s*axes:\s*([2-9]),\s*"
            r"multiplier:\s*'([2-9]),0',\s*price:\s*'R\$ ([0-9]+,[0-9]{2})',\s*type:\s*'pesado'",
            page)
        if [(a,m) for a,m,_ in rows] != [(str(n),str(n)) for n in range(2,10)]:
            raise ValueError('categorias de pesados da Rota do Pará alteradas')
        rates = {a:cents(v) for a,_,v in rows}
        if any(2*v != int(a)*rates['2'] for a,v in rates.items()):
            raise ValueError('multiplicador incompatível na Rota do Pará')
        return 'rota do para | pesado | 2 a 9 eixos', [rates]
    if kind=='motiva':
        return motiva(page,norm)
    if kind=='arteris':
        return arteris(page,norm,cents,Tables)
    if kind=='mogiana':
        return mogiana(page,norm,cents,download)
    if kind=='eixosp':
        from leitura_png import eixo
        return eixo(page,download)
    s=norm(unescape(re.sub('<[^>]+>',' ',page)))
    if kind=='viarondon':
        if 'passeio comercial (por eixos) motocicleta' not in s:
            raise ValueError('ordem de valores alterada')
        rows=re.findall(r'([a-z]+ km \d+) r\$ [\d.]+ r\$ (\d+\.\d\d) r\$ [\d.]+',s)
        return ' | '.join(k for k,v in rows),[linear(cents(v.replace('.',','))) for k,v in rows]
    if kind=='iguacu':
        import json
        from decimal import Decimal
        blob,=re.findall(r'const tollsData = (\[.*?\]);\s*$',page,re.M)
        items=json.loads(blob,parse_float=Decimal)
        labels,cols=[],[]
        # O tarifário oficial tem rodagem dupla de 2 a 8. O campo
        # de 9 eixos no mapa repete 8, por isso não há extrapolação.
        keys=['pequeno','medio']+['grande_'+str(n)+'_eixos' for n in range(4,9)]
        for item in items:
            if item['status']!=1:
                raise ValueError('verificar praça da EPR Iguaçu')
            labels.append(str(item['id'])+' '+norm(item['title']))
            col={}
            for n,key in enumerate(keys,2):
                amount=item['caminhao_'+key]*100
                if int(amount)!=amount or amount<=0 or amount!=n*item['carro']*100:
                    raise ValueError('multiplicador da EPR divergente')
                col[str(n)]=int(amount)
            cols.append(col)
        return ' | '.join(labels),cols
    if kind=='morro':
        matches=re.findall(r'([2-9]) dupla cat (\d+) r\$ (\d+,\d\d)',s)
        if [m[1] for m in matches]!=['02','03','04','05','06','10','11','12']:
            raise ValueError('categorias MT-130 alteradas')
        costs={n:cents(v) for n,cat,v in matches}
        if set(costs)!=set('23456789') or any(2*v!=int(n)*costs['2'] for n,v in costs.items()):
            raise ValueError('valores MT-130 inconsistentes')
        return 'MT-130 comercial',[costs]
    if kind=='santamaria':
        matches=re.findall(r'categoria ([ivx]+): (caminhao[^$]{1,110})r\$ (\d+,\d\d)',s)
        if [m[0] for m in matches]!=['ii','iv','vi','vii','viii']:
            raise ValueError('categorias da RSC-287 alteradas')
        # O texto da VI repete "5 eixos". Só aceitar com os cinco
        # multiplicadores confirmados pelos valores da tabela.
        amounts=[cents(m[2]) for m in matches]
        if any(v*2!=n*amounts[0] for n,v in enumerate(amounts,2)):
            raise ValueError('multiplicador comercial da RSC-287')
        return 'II IV VI VII VIII',[dict(zip('23456',amounts))]
    if kind=='rota116':
        p=Tables()
        p.feed(page)
        table,=p.tables
        labels,prices=[],{}
        for row in table[1:]:
            desc,axis,mult,val=[norm(''.join(c)) for c in row]
            if 'dupla' in axis or '7d' in axis:
                labels.append(axis+' x'+mult)
                for n in re.findall('[2-7]',axis.split(' eixos')[0]):
                    if n in prices:
                        raise ValueError('eixos duplicados')
                    prices[n]=cents(val)
        if set(prices)!=set('234567') or len(set(prices[n] for n in '3456'))!=1:
            raise ValueError('revisar categorias da RJ-116')
        return ' | '.join(labels),[prices]
    raise ValueError('formato desconhecido')
