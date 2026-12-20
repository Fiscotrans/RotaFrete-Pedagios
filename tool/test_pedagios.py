import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import atualizar_pedagios as up


def tabela(base,uf="Sudeste"):
    head = '<table><tr><th>'+uf+'</th></tr>'
    return head + ''.join(
        f'<tr><td>{n}</td><td>Caminhão</td><td>{n}</td><td>Dupla</td><td>{n},0</td><td>{n*base},00</td></tr>'
        for n in range(2,7)
    ) + '</table>'


class Precos(unittest.TestCase):
    def setUp(self):
        self.src = {'kind':'antt','header':'sudeste','width':1,'url':'https://exemplo.invalid','map':{'A':[0]}}
        self.old = up.stage(self.src,{'A':[None]*12+[{}]},tabela(10),'2026-01-01',True)

    def test_apenas_categorias_publicadas(self):
        src = dict(self.src,publishedOnly=True)
        row = up.stage(src,self.old,tabela(11),'2026-10-01')['A']
        self.assertIsNone(row[7])
        self.assertEqual(row[12]['rates'][0]['6'],6600)
        self.assertNotIn('9',row[12]['rates'][0])

    def test_rota_para(self):
        page = ''.join(f"category: 'Caminhão', axes: {n}, multiplier: '{n},0', "
                       f"price: 'R$ {12*n},00', type: 'pesado'" for n in range(2,10))
        src = dict(self.src,kind='rotapara',header='rota do para | pesado | 2 a 9 eixos')
        self.assertEqual(up.extract(src,page)['A'][0]['9'],10800)
        for bad in (page+page,page.replace('72,00','71,00'),page.replace("multiplier: '6,0'", "multiplier: '5,0'"),
                    page.replace('pesado','leve',1)):
            with self.assertRaises(ValueError):
                up.extract(src,bad)

    def test_reajuste(self):
        new = up.stage(self.src,self.old,tabela(11),'2026-10-01')
        self.assertEqual(new['A'][7],1100)
        self.assertEqual(new['A'][12]['rates'][0]['6'],6600)
        self.assertEqual(self.old['A'][7],1000)

    def test_rejeita_dados_incompletos_ou_divergentes(self):
        for page in ('<html>erro</html>',tabela(0),tabela(14),tabela(11,'Outro'),tabela(10).replace('60,00','70,00'),tabela(10).replace('20,00','-')):
            with self.subTest(html=page):
                with self.assertRaises(ValueError):
                    up.stage(self.src,self.old,page,'2026-10-01')
                self.assertEqual(self.old['A'][7],1000)

    def test_escrita_invalida_preserva_destino(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)/'precos.json'
            up.save(dest,self.old)
            with self.assertRaises(TypeError):
                up.save(dest,{'a':set()})
            self.assertEqual(json.loads(dest.read_bytes()),self.old)

    def test_antt_mudanca_e_duplicidade(self):
        from cadastro import BASELINE, CAMPOS, comparar
        baseline=json.loads(BASELINE.read_bytes())
        rows=[dict(zip(CAMPOS,r)) for r in baseline]
        self.assertEqual(comparar(baseline,rows[::-1])['divergencias'],0)
        rows[0]['situacao']='Inativo'
        self.assertEqual(comparar(baseline,rows)['divergencias'],2)
        self.assertEqual(comparar(baseline,rows+rows[-1:])['divergencias'],3)
        active={r[0] for r in json.loads(up.BASE.read_bytes())}
        self.assertTrue(all(r[-1].startswith('!') or r[-1] in active for r in baseline))
        with self.assertRaises(ValueError):
            comparar(baseline,[])

    def test_conferencia_de_imagens(self):
        from monitor import check_images,sha256
        url='https://example.org/1.png'
        refs={'A':{'page':'https://example.org','files':{url:sha256(b'ok').hexdigest()}}}
        cb=lambda u,binary=False: b'ok' if binary else url
        self.assertIsNone(check_images(refs,cb)['A'])
        self.assertTrue(check_images(refs,lambda u,binary=False:b'nova' if binary else url)['A'])
        self.assertTrue(check_images(refs,lambda u:'outra')['A'])

    def test_png_invalido(self):
        from leitura_png import pixels
        for data in (b'html',b'\x89PNG\r\n\x1a\n'+b'xxxxIHDR'+b'x'*17):
            with self.assertRaises(ValueError):
                pixels(data)

    def test_motiva_sentidos_e_fim_de_semana(self):
        from concessionarias import motiva
        def field(k,v):
            return f'element--{k} " data-elementValue="{v}"'
        header=field('vehicleType','Comercial')+''.join(field('multiplier'+word+'Axle',n)
            for n,word in enumerate('Two Three Four Five Six Seven Eight Nine'.split(),2))
        gate=field('type','Toll')+field('title','Praça')+field('street','RJ')+field('priceCents','1840.0')+field('priceOnWeekendsCents','3060.0')
        cols=motiva(header+gate+gate,up.norm)[1]
        self.assertEqual([m['6'] for m in cols],[11040,18360])
        with self.assertRaises(ValueError):
            motiva(header+gate+gate.replace('1840','2100'),up.norm)
        with self.assertRaises(ValueError):
            motiva(header.replace('Six','Five')+gate,up.norm)

    def test_manual_e_tag(self):
        from concessionarias import arteris
        page='<title>SP</title><table><tr><th>Cat</th><th>Tipo</th><th>Numero de eixos</th><th>Pagamento manual</th><th>Vias de pagamento automatico</th></tr>'
        for n in range(2,10):
            page+=f'<tr><td>{n}</td><td>Caminhão</td><td>{n}</td><td>R$ {n*10},10</td><td>R$ {n*9},00</td></tr>'
        page+='</table>'
        self.assertEqual(arteris(page,up.norm,up.cents,up.Tables)[1][0]['6'],6010)
        with self.assertRaises(ValueError):
            arteris(page.replace('Pagamento manual','Automático'),up.norm,up.cents,up.Tables)

    def test_cobertura_e_precos(self):
        import re
        rows=json.loads(up.BASE.read_bytes())
        gates={r[0]:r for r in rows}
        self.assertTrue(all(re.fullmatch('[A-Z]{2}-[0-9]{3}',r[2]) for r in rows))
        self.assertTrue(all(r[7] or r[12].get('rates') or r[12].get('review') for r in rows))
        for key in ['F027','F028','F091','F092','S001','S028','S075']:
            self.assertTrue(gates[key][12]['review'])
        mg = [gates[f'FEG{n:02}'] for n in range(1,10)]
        self.assertEqual([r[2] for r in mg],['BR-116']*5+['BR-251']*4)
        self.assertTrue(all(r[12]['flow'] and r[12]['automatic'] and r[7] is None for r in mg))
        self.assertEqual(len({tuple(r[5:7]) for r in mg}),9)
        self.assertEqual(gates['F027'][8],'Ecovias Rio Minas')
        self.assertNotIn('9',gates['S140'][12]['rates'][0])
        self.assertNotIn('8',gates['RJ116P1'][12]['rates'][0])
        self.assertEqual(gates['VIALAGOS'][12]['period'],'weekend')
        for row in rows:
            if not row[12].get('automatic') or row[7] is None:
                continue
            for n,c in row[12]['rates'][0].items():
                self.assertEqual(c,row[7]*int(n))

    def test_coerencia_do_catalogo(self):
        gates = json.loads(up.BASE.read_bytes())
        ids = [r[0] for r in gates]
        self.assertEqual(len(ids),len(set(ids)))
        refs = {key: s['url'] for s in json.loads(up.SOURCES.read_bytes()) for key in s['map']}
        for row in gates:
            self.assertEqual(len(row),13)
            self.assertTrue(-35<row[5]<6 and -75<row[6]<-32)
            if row[12].get('automatic'):
                self.assertEqual(refs.pop(row[0]),row[9])
            for costs in row[12].get('rates',[]):
                self.assertIn('6',costs)
                self.assertTrue(all(isinstance(n,int) and n>0 for n in costs.values()))
        self.assertFalse(refs)


if __name__ == '__main__':
    unittest.main()
