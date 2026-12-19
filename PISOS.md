# Pisos de frete

O fluxo pisos.yml consulta diariamente às 10h37 UTC a [referência de diesel da ANTT](https://www.gov.br/antt/pt-br/assuntos/cargas/politica-nacional-de-pisos-minimos-de-frete/indicador-do-oleo-diesel-s10) e lê o anexo da Portaria SUROC indicada no ANTTlegis. A data checked registra a consulta à fonte. Cada item de versions inclui início de vigência, número, ano e linhas com tabela, carga, eixos, CCD e CC. Mantêm-se as oito últimas versões.

Se o formato, metodologia, matriz, vigência ou coeficientes mudarem fora dos limites do coletor, o fluxo para sem publicar. Confira o ato e o DOU. Ajuste o leitor e os testes se necessário. A fonte pode demorar a indicar uma portaria nova. O valor do diesel sozinho nunca gera coeficientes.

Verificação local com `python3 -B tool/test_pisos.py` e `python3 -B tool/pisos.py`. O arquivo só contém tarifas públicas e metadados.
