# Alertas de perda de vegetação nativa em São Roque (SP)

Estudo demonstrativo independente — Letícia Ribeiro dos Santos, mestranda em Meteorologia (IAG/USP).

## Objetivo

Examinar os alertas publicados com interseção espacial positiva no município, considerando o ano de detecção de 2019 a 2025. A aplicação não é um produto oficial do MapBiomas nem parte dos resultados da dissertação.

## Resultados

A base consultada contém 550.607 feições (snapshot de 16/12/2026). Foi identificado um alerta no período, código 915784, detectado em 31/05/2023, com 0.696893 ha dentro do município. A área informada pela fonte é 0,70 ha. A geometria original era inválida e foi reparada; a alteração de área calculada foi desprezível, mas isso não constitui validação física da geometria. A conferência computacional com o GeoPackage e CSV anteriores foi aprovada.

![Mapa municipal e detalhe do alerta — prévia](mapa.png)

![Área anual dos alertas — prévia](grafico.svg)

[Estatísticas anuais em CSV](estatisticas.csv).

Um alerta adicional de 2026, código 1592874, atribuído a Mairinque, apresentou 0.056930 ha dentro de São Roque (aproximadamente 2,16% da geometria total). Ele foi excluído da série de 2019–2025.

## Método

- Limite municipal IBGE 2024, código 3550605.
- Conferência de CRS, transformação para SIRGAS 2000 / UTM 23S (EPSG:31983).
- Seleção espacial por caixa envolvente ampliada em 5 km, seguida de interseção geométrica com o limite municipal.
- Reparo de geometrias inválidas, união por código de alerta quando necessário e cálculo planimétrico em hectares.
- Agrupamento por ano de detecção e conferência de consistência dos resultados.

O [exemplo de recorte com GDAL/OGR](recorte_alertas.py), preparado com assistência de IA, demonstra o procedimento em formato portátil. Não é o script original de auditoria; requer execução e verificação próprias. No ambiente Python com GDAL, informe o Shapefile descompactado, o GeoPackage contendo apenas o limite de São Roque e o nome de um CSV novo. A base nacional não acompanha este repositório.

## Limitações

Anos com zero registros não comprovam ausência de desmatamento. Os sistemas de detecção têm limitações de cobertura, resolução e capacidade de identificar eventos. As áreas correspondem à soma dos recortes por código, não necessariamente à área territorial única quando existem sobreposições entre códigos. Alertas não estabelecem legalidade ou responsabilidade. A base dinâmica utilizada não é a versão congelada do RAD2025. As figuras são prévias cartográficas; não implicam validação independente por imagens ou trabalho de campo.

## Fontes

- [MapBiomas Alerta — dados publicados](https://plataforma.alerta.mapbiomas.org/downloads), acesso em 16/12/2026. Dados e alertas: MapBiomas Alerta.
- [MapBiomas Alerta — metodologia](https://alerta.mapbiomas.org/metodo-mapbiomas-alerta/).
- [IBGE — malhas territoriais](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais.html), malha municipal 2024.
- MapBiomas, RAD2025, 2026. DOI: https://doi.org/10.58053/MapBiomas/YMT6I2 (referência metodológica, não a versão da base utilizada).
