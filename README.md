# Pedágios do Brasil • RotaFrete

[Baixar base v1](https://raw.githubusercontent.com/Fiscotrans/RotaFrete-Pedagios/main/v1.json) · [Fontes automáticas](tool/fontes.json) · [Histórico de alterações](https://github.com/Fiscotrans/RotaFrete-Pedagios/commits/main/)

O catálogo é uma referência de planejamento para transporte de carga. A cobertura é parcial. A ausência de uma praça não prova isenção. Confira a vigência, eixos, sentido, tarifas especiais, tags, isenções e o enquadramento da viagem com a concessionária. Uma linha pode representar um sentido de cobrança.

## Atualização

O GitHub Actions verifica as fontes diariamente às 08h23 UTC, com horário de execução sujeito à fila do GitHub. O mantenedor pode também executar **Actions → Atualizar pedágios → Run workflow**. O resumo da execução indica as fontes com pendência. Com falha em metade ou mais das fontes de coleta, a publicação é interrompida. Com falhas isoladas, são preservados os preços e a data da última consulta válida na fonte correspondente. A Eixo SP usa reconhecimento de dígitos por correspondência exata, com verificação da praça, layout e coerência dos oito valores comerciais. Outras 26 imagens recebem verificação de alterações sem publicação cega de preços. O cadastro da ANTT também é consultado diariamente.

[Ver cobertura por UF e a revisão dos 48 registros pendentes](COBERTURA.md). A revisão de 20/12/2026 inclui 495 registros em 16 UFs, com 80 em Free Flow e 344 associados às 71 fontes de atualização de preços. O campo pending informa erros de coleta. O campo review informa quantos registros exigem conferência na rota. Eles são independentes.

O relatório de diferenças cadastrais fica em build/pedagios/ultima.json e no resumo do GitHub Actions. Antes de mudar tool/referencia_antt.json, confirme o contrato, a situação da cobrança e o sentido. As colunas estão na ordem de CAMPOS em tool/cadastro.py, seguidas pelo ID ou pela justificativa de exclusão. A referência de imagens está em tool/imagens.json. Uma mudança de layout ou de endereço exige conferir a fonte antes de atualizar o mapeamento.

Para preparar uma revisão local, use Python 3.10 ou superior na raiz do repositório. O atualizador só usa a biblioteca padrão.

    python -B tool/atualizar_pedagios.py
    python -B tool/test_pedagios.py
    python -B tool/publicar.py

Saída 2 do atualizador significa que há pendências. Consulte build/pedagios/ultima.json. Antes de adicionar uma praça, verifique posição, rodovia, sentido e categoria. IDs devem permanecer estáveis. Atualize assets/gates.json e, para novas tabelas suportadas, o mapa de colunas em tool/fontes.json. Um valor de categoria já representa o veículo inteiro.

## Formato de distribuição

O arquivo v1.json reúne revision (segundos UTC), format, count, priced, freeFlow, checkedSources, pending, sha256 e payload. Payload é uma string JSON em UTF-8 com os registros de assets/gates.json. O SHA-256 permite detectar corrupção dessa string. A origem confiável é o endereço HTTPS do repositório. A sequência de campos em cada registro é identificador, praça, rodovia, km, sentido, latitude, longitude, centavos por eixo, concessionária, URL oficial, UF, mínimo de eixos e metadados. Valor ausente não equivale a zero.

Para fontes com publishedOnly em tool/fontes.json, o coletor mantém apenas as categorias publicadas, sem extrapolar preços por eixo. Em rates, cada chave é a quantidade de eixos e cada valor é a tarifa em centavos. Para as praças com duas tabelas, a normal vem primeiro e a especial vem depois. Em checked fica a data de referência ou da conferência, sem garantia de vigência. Os campos automatic, flow e review indicam atualização automática, pórtico e necessidade de conferência. Os preços paulistas com link geral da ARTESP têm como fonte o [anexo do DOE-SP](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=51).

## Fontes e atribuições

- [ANTT, dados abertos](https://dados.antt.gov.br/dataset/praca-de-pedagio), [Free flow](https://www.gov.br/antt/pt-br/free-flow) e páginas públicas de concessionárias indicadas nos registros.
- [Praças](https://github.com/Sem-Parar/SEM-PARAR-PEDAGIOS) e [Free flow](https://github.com/Sem-Parar/SEM-PARAR-FREE-FLOW) do Sem Parar sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Seleção, normalização, associação de coordenadas e acréscimo de tarifas.
- Coordenadas complementares © [colaboradores do OpenStreetMap](https://www.openstreetmap.org/copyright). A base geográfica derivada é oferecida sob [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). O campo osm identifica os nós utilizados. O arquivo editável está em [assets/gates.json](assets/gates.json).
