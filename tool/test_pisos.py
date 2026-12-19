from copy import deepcopy
from datetime import date
import json
import unittest
import pisos


class TestPisos(unittest.TestCase):
    def setUp(self):
        self.old = json.loads(pisos.FILE.read_text('utf8'))
        self.next = deepcopy(self.old['versions'][-1])
        self.next['start'] = '2099-01-01'

    def test_matriz(self):
        self.assertEqual(len({tuple(row[:3]) for row in self.next['rows']}), 272)
        self.assertEqual(pisos.merge(self.old, self.next, date.today())['versions'][-1], self.next)

    def test_variacao(self):
        self.next['rows'][1][3] *= 2
        with self.assertRaises(ValueError):
            pisos.merge(self.old, self.next, date.today())

    def test_regressao(self):
        self.next['start'] = '2000-01-01'
        with self.assertRaises(ValueError):
            pisos.merge(self.old, self.next, date.today())

    def test_fonte(self):
        with self.assertRaises(ValueError):
            pisos.reference('<a href="https://example.org">Portaria SUROC nº 33 de 2027</a>')
        with self.assertRaises(ValueError):
            pisos.parse_rows('TABELA A - sem dados')


if __name__ == '__main__':
    unittest.main()
