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

    def test_tabela_substituida(self):
        image = b'imagem local'
        refs = [{'url':'https://example.org/1.png', 'sha256':up.hashlib.sha256(image).hexdigest(),'id':1}]
        def fake(url,binary=False):
            return image if binary else refs[0]['url']
        self.assertFalse(up.watch_eixo(refs,fake))
        refs[0]['sha256']='alterado'
        self.assertEqual(up.watch_eixo(refs,fake),[1])
        self.assertEqual(up.watch_eixo(refs,lambda u:''),[1])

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
