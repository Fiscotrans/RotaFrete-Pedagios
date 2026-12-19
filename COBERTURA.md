# Cobertura dos pedágios do RotaFrete

Revisão de 19/12/2026. A unidade é um registro da central. Duas saídas ou dois sentidos podem ter registros separados. Uma praça com cobrança idêntica nos dois sentidos pode ter registro único. Uma faixa de cabine ou uma combinação de entrada e saída não representa, por si só, um pedágio adicional.

## Como interpretar a cotação

- A central passou de 391 para 482 registros. Todos têm alguma referência para caminhão. O preço depende da quantidade de eixos e pode depender de horário ou acesso. Um campo vazio nunca significa gratuidade.
- A atualização automática de preços abrange 328 registros. Há 26 tabelas em imagem acompanhadas por comparação de conteúdo, cobrindo 88 registros. Dez da EPR Iguaçu também têm leitura automática pelo mapa da concessionária. Nos demais 78, a troca de imagem gera aviso para o mantenedor. Outros 76 registros usam referências manuais.
- A marca de revisão em 70 registros impede que o valor entre automaticamente no subtotal. Ocorre em acessos de saída, pontos aproximados, categorias ou tarifas a confirmar. Mesmo nos demais, o operador precisa conferir a rota completa quando a cobertura é parcial.
- Em **Pedágios**, use a busca por nome, rodovia ou operador e o filtro por UF. Abra a linha para ver as categorias e a fonte. Use **Atualizar agora** para consultar a central. O preço exibido é o da categoria completa, antes de descontos de TAG ou frequência.
- Na [ViaLagos](https://rodovias.motiva.com.br/vialagos/servicos/calcular-pedagio/) confira o período. Na [RJ-116](https://www.agetransp.rj.gov.br/operadoras/rota116) o regulador agrupa de 3 a 6 eixos na mesma categoria e a página cita vigência em 2025. Confirme antes de usar. A [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) informa valores provisórios e o simulador comercial vai até 6 eixos.
- Em [Santa Lúcia](https://epriguacu.com.br/pedagio-eletronico/), o km 154 atende o norte e o km 156,1 o sul. A [tabela da EPR Iguaçu](https://epriguacu.com.br/tarifas/) termina em oito eixos. O mapa repete o último valor para nove. A central deixa a nona categoria pendente.

## Levantamento nas 27 unidades da Federação

Um zero indica ausência de registros na versão publicada. Não permite concluir que a UF não cobra pedágio. Novas concessões, travessias, acessos urbanos e trechos dinâmicos exigem pesquisa adicional. A [estimativa setorial de 1.800](https://blog.sempararempresas.com.br/pedagio/tudo-que-voce-precisa-saber-sobre-os-pedagios-nas-rodovias-brasileiras/) não foi usada para calcular percentual de cobertura. O [TCU](https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/ausencia%2520de%2520custos%2520unit%25C3%25A1rios%2520na%2520proposta/%2520/DTRELEVANCIA%2520desc%252C%2520NUMACORDAOINT%2520desc/18) registra a dificuldade de obter um total nacional consolidado.

| UF | Registros | Free Flow | Preço automático | Conferir antes de somar |
|---|---:|---:|---:|---:|
| AC | 0 | 0 | 0 | 0 |
| AL | 0 | 0 | 0 | 0 |
| AM | 0 | 0 | 0 | 0 |
| AP | 0 | 0 | 0 | 0 |
| BA | 6 | 0 | 6 | 0 |
| CE | 0 | 0 | 0 | 0 |
| DF | 0 | 0 | 0 | 0 |
| ES | 7 | 0 | 7 | 0 |
| GO | 30 | 14 | 30 | 0 |
| MA | 0 | 0 | 0 | 0 |
| MG | 79 | 9 | 46 | 5 |
| MS | 18 | 0 | 9 | 0 |
| MT | 24 | 2 | 15 | 0 |
| PA | 1 | 0 | 1 | 0 |
| PB | 0 | 0 | 0 | 0 |
| PE | 5 | 0 | 5 | 2 |
| PI | 4 | 0 | 0 | 0 |
| PR | 41 | 10 | 34 | 7 |
| RJ | 22 | 3 | 22 | 6 |
| RN | 0 | 0 | 0 | 0 |
| RO | 7 | 7 | 7 | 0 |
| RR | 0 | 0 | 0 | 0 |
| RS | 28 | 6 | 12 | 0 |
| SC | 11 | 0 | 11 | 0 |
| SE | 0 | 0 | 0 | 0 |
| SP | 197 | 20 | 121 | 50 |
| TO | 2 | 0 | 2 | 0 |
| Total | 482 | 71 | 328 | 70 |

## Cadastro federal

A [base de praças da ANTT](https://dados.antt.gov.br/dataset/praca-de-pedagio), atualizada em 17/12/2026, forneceu 289 linhas em 13 UFs. A central relacionou 218 delas a 209 registros. As outras 71 ficam separadas no arquivo de conferência.

| Motivo | Linhas |
|---|---:|
| Pares de entrada e saída da Dutra que dependem de pista, horário e trajeto | 51 |
| Concessões anteriores, incluindo [Ecosul](https://www.gov.br/antt/pt-br/assuntos/ultimas-noticias/antt-formaliza-encerramento-do-contrato-da-ecosul-no-polo-rodoviario-de-pelotas), [Rodovia do Aço](https://www.gov.br/antt/pt-br/assuntos/ultimas-noticias/antt-e-ministerio-dos-transportes-decidem-pela-rescisao-do-contrato-de-concessao-da-rodovia-do-aco-por-ineficiencia) e Concer | 11 |
| RioSP em sobreposição com [Ecovias Rio Minas](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/ecoriominas/revisoes-e-reajustes/localizacao-das-pracas-de-pedagio) | 2 |
| Sobreposição entre Concebra e Way-153 | 2 |
| Validadores de Rolândia | 2 |
| Pórticos de Floresta a confirmar antes de adicionar à praça convencional | 2 |
| Posição defasada em Mairiporã | 1 |

O atualizador compara diariamente o JSON publicado no portal com a referência. A última coluna de `tool/referencia_antt.json` contém o identificador da central ou o motivo de exclusão. Alteração de situação, sentido, km ou coordenadas entra no relatório. A revisão impede que um validador vire uma nova cobrança. O cadastro não fornece preços por eixo.

## Ampliação estadual

As novas referências incluem, entre outras, [CS Grãos do Piauí](https://csgraosdopiaui.com.br/), [EGR](https://www.egr.rs.gov.br/tarifas) e [seu mapa](https://www.egr.rs.gov.br/pracas-de-pedagio), [Morro da Mesa](https://morrodamesa.com.br/tarifas-e-pedagio/), [Via Brasil MT-320](https://mt320.com.br/tarifas-e-formas-de-pagamento/), [EPR Triângulo](https://eprtriangulo.com.br/operacoes/), [EPR Sul de Minas](https://eprsuldeminas.com.br/operacoes/), [EPR Vias do Café](https://eprviasdocafe.com.br/operacoes/) e [Via Nascentes](https://viaappia.com.br/nascentes-tarifas/). Para Nova Ponte e Perdizes, confirmar a posição no trajeto devido a divergências ou aproximações do mapa. Siglas como ERS e RSC aparecem como RS na busca de rotas. A sigla original fica em `officialRoad`.

## Os 48 registros que estavam sem preço

Valores de referência em reais para o veículo de seis eixos na data desta revisão. A coluna de conferência é independente da coleta automática. A central publicada prevalece sobre esta fotografia.

| ID | Local | Rodovia | Seis eixos | Coleta de preço | Conferir | Fonte |
|---|---|---|---:|---|---|---|
| F027 | P04 Viúva Graça | BR-116 | 103,20 | Automática | Sim | [Ecovias Rio Minas](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/ecoriominas/revisoes-e-reajustes/tarifas-de-pedagios) |
| F028 | P05 Viúva Graça B | BR-116 | 103,20 | Automática | Sim | [Ecovias Rio Minas](https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes/ecoriominas/revisoes-e-reajustes/tarifas-de-pedagios) |
| S001 | Raimundo Pereira de Magalhães | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S002 | Bandeirantes | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S003 | Anhanguera | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S004 | Castello Branco, pista externa | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S005 | Castello Branco, pista interna | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S006 | Padroeira | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S007 | Raposo Tavares | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S008 | Régis Bittencourt | SP-021 | 21,90 | Automática | Sim | [RodoAnel Oeste](https://rodovias.motiva.com.br/anel-oeste/servicos/calcular-pedagio/) |
| S009 | Parelheiros | SP-021 | 34,20 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S010 | Imigrantes | SP-021 | 34,20 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S011 | Anchieta | SP-021 | 34,20 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S012 | Interligação Sul-Leste | SP-021 | 34,20 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S013 | Mauá • Papa João XXIII (Sul) | SP-021 | 34,20 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S014 | Ayrton Senna | SP-021 | 25,80 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S015 | Dutra | SP-021 | 25,80 | Manual | Sim | [SPMar](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=52) |
| S026 | Sorocaba | SP-075 | 45,00 | Automática | Não | [Motiva Sorocabana](https://rodovias.motiva.com.br/sorocabana/servicos/calcular-pedagio/) |
| S027 | Indaiatuba | SP-075 | 121,80 | Manual | Não | [Via Colinas](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=51) |
| S028 | Indaiatuba (bloqueio) | SP-075 | 121,80 | Manual | Sim | [Via Colinas](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=51) |
| S055 | Guatapará | SP-255 | 127,00 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/guatapara/) |
| S056 | Boa Esperança do Sul | SP-255 | 75,10 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/boa-esperanca-do-sul/) |
| S057 | Jaú | SP-255 | 43,90 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/jahu/) |
| S058 | Botucatu | SP-255 | 47,90 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/botucatu/) |
| S060 | Itaí | SP-255 | 52,00 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/itai/) |
| S061 | Coronel Macedo | SP-255 | 52,00 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/coronel-macedo/) |
| S071 | Osasco | SP-280 | 25,20 | Manual | Sim | [Ecovias Raposo Castello](https://ecoviasraposocastello.com.br/noticias/castello-branco-entra-em-nova-fase-de-modernizacao-com-instalacao-dos-porticos-do-pedagio-eletronico/) |
| S072 | Barueri | SP-280 | 25,20 | Manual | Sim | [Ecovias Raposo Castello](https://ecoviasraposocastello.com.br/noticias/castello-branco-entra-em-nova-fase-de-modernizacao-com-instalacao-dos-porticos-do-pedagio-eletronico/) |
| S073 | Itapevi | SP-280 | 58,80 | Manual | Sim | [Ecovias Raposo Castello](https://ecoviasraposocastello.com.br/noticias/castello-branco-entra-em-nova-fase-de-modernizacao-com-instalacao-dos-porticos-do-pedagio-eletronico/) |
| S074 | Itu | SP-280 | 79,20 | Automática | Não | [Motiva Sorocabana](https://rodovias.motiva.com.br/sorocabana/servicos/calcular-pedagio/) |
| S075 | Boituva (bloqueio) | SP-280 | 87,00 | Manual | Sim | [Via Colinas](https://do-api-publication-pdf.doe.sp.gov.br/v1/editions/aaa2e3f8-d4f3-4c2d-a681-cb59638d200b#page=51) |
| S113 | Araraquara | SP-310 | 136,80 | Manual | Não | [Ecovias Noroeste Paulista](https://www.ecoviasnoroestepaulista.com.br/noticias/novas-tarifas-de-pedagio-entram-em-vigor-em-1o-de-maio-nas-rodovias-da-ecovias-noroeste-paulista/) |
| S114 | Agulha | SP-310 | 82,80 | Manual | Não | [Ecovias Noroeste Paulista](https://www.ecoviasnoroestepaulista.com.br/noticias/novas-tarifas-de-pedagio-entram-em-vigor-em-1o-de-maio-nas-rodovias-da-ecovias-noroeste-paulista/) |
| S115 | Catiguá | SP-310 | 118,80 | Manual | Não | [Ecovias Noroeste Paulista](https://www.ecoviasnoroestepaulista.com.br/noticias/novas-tarifas-de-pedagio-entram-em-vigor-em-1o-de-maio-nas-rodovias-da-ecovias-noroeste-paulista/) |
| S116 | São Carlos | SP-318 | 61,90 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/sao-carlos/) |
| S127 | Santa Rita do Passa Quatro | SP-330 | 66,80 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/santa-rita-do-passa-quatro/) |
| S128 | São Simão | SP-330 | 66,80 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/sao-simao/) |
| S138 | Batatais | SP-334 | 74,10 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/batatais/) |
| S139 | Restinga | SP-334 | 74,10 | Automática | Não | [Arteris ViaPaulista](https://www.arteris.com.br/nossas-rodovias/viapaulista/tarifas/tarifa-por-trecho/restinga/) |
| S140 | Jaguariúna | SP-340 | 52,80 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S141 | Estiva Gerbi | SP-340 | 46,80 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S142 | Casa Branca | SP-340 | 48,90 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S143 | Mococa | SP-340 | 48,60 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S144 | Pinhal | SP-342 | 62,70 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S145 | Águas da Prata | SP-342 | 27,60 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S146 | Aguaí | SP-344 | 37,80 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S147 | São João da Boa Vista | SP-344 | 44,40 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
| S153 | Itobi | SP-350 | 64,50 | Automática | Sim | [Rota Mogiana](https://www.rotamogiana.com.br/tarifas) |
