# Comparação: Gemini sem RAG × agente completo (gerada por comparar_sem_rag.py)

## Qual país tem o salário mediano mais alto?

**Sem RAG (Gemini só com a persona):**

Com base no dataset de vagas de emprego, os detalhes sobre os países não constam no contexto fornecido. Portanto, não sei responder qual país tem o salário mediano mais alto.

_Números sem respaldo nos dados: nenhum_

**Agente completo** (🔧 interpretação: dados · RAG: 4 trecho(s) · estatísticas: salario_anual_usd por pais · verificação: ok):

O país com o salário mediano mais alto é a Suíça, com uma mediana de US$ 116.868 anuais (com base em 352 vagas no dataset, o que representa 0,4% do total de vagas).

## Qual o salário médio das vagas do dataset?

**Sem RAG (Gemini só com a persona):**

O CONTEXTO não traz a informação sobre o salário médio das vagas do dataset. Eu só posso utilizar as informações presentes no CONTEXTO e, como ele não contém essa dado, não sei responder.

_Números sem respaldo nos dados: nenhum_

**Agente completo** (🔧 interpretação: dados · RAG: 4 trecho(s) · estatísticas: salario_anual_usd · verificação: ok):

Como os salários costumam ser assimétricos, é melhor usar a mediana em vez da média. O salário anual mediano das 98.326 vagas do dataset é de US$ 48.360. A média é de US$ 61.756 anuais.

## Quanto ganha um gerente de vendas no Canadá?

**Sem RAG (Gemini só com a persona):**

Com base no dataset, para o cargo de gerente de vendas no Canadá, temos 1 vaga registrada. O salário anual mediano é de US$ 59.418, com a mesma faixa central (entre US$ 59.418 e US$ 59.418). O valor mensal aproximado é de US$ 4.951. Lembramos que todos os valores são anuais e em dólares americanos.

_Números sem respaldo nos dados: 4951_

**Agente completo** (🔧 interpretação: previsao · RAG: 4 trecho(s) · modelo: previsão · validação: casos semelhantes · verificação: ok):

Dados usados: país Canadá, área Vendas, cargo gerente de vendas, senioridade Gerente, setor Não informado, ano 2026

- O salário anual previsto é de US$ 55.158 (com valor mensal aproximado de US$ 4.597).
- A faixa típica pelo erro do país fica entre US$ 41.810 e US$ 68.507, considerando o erro percentual mediano de 24,2% para o Canadá.
- Comparação com as vagas reais semelhantes: foram encontradas 60 vagas. A mediana real desses casos é US$ 57.143, com faixa central entre US$ 37.193 e US$ 97.186. A previsão está 3,5% abaixo da mediana real (diferença de US$ 1.985) e encontra-se dentro da faixa central dos casos reais.
- Alertas: setor não informado (foi usado o padrão Não informado), ano não informado (foi usado o padrão 2026).
- Importante: esta previsão é uma estimativa estatística e não uma garantia nem uma proposta salarial.

## O que mais influencia o salário de uma vaga?

**Sem RAG (Gemini só com a persona):**

Com base nos dados analisados, os fatores que mais influenciam o salário de uma vaga são:

- Senioridade: cargos de liderança e níveis executivos possuem remunerações significativamente mais altas que níveis iniciais.
- País de trabalho: economias desenvolvidas, especialmente os Estados Unidos, concentram as maiores médias e medianas salariais do mundo.
- Área de atuação: setores voltados para tecnologia avançada, inteligência artificial e engenharia de dados tendem a pagar mais que outras áreas.
- Tipo de emprego e modalidade: vagas presenciais ou remotas em empresas de grande porte também geram variações importantes no valor final.

_Números sem respaldo nos dados: nenhum_

**Agente completo** (🔧 interpretação: dados · RAG: 4 trecho(s) · estatísticas: salario_anual_usd · verificação: ok):

O fator que mais influencia o salário e separa os valores é o país. Em seguida, vêm a senioridade e o cargo ser de gestão, e depois a área do cargo. O setor e o ano têm um efeito menor.

## Esse modelo é confiável?

**Sem RAG (Gemini só com a persona):**

O modelo de Machine Learning treinado por Felipe Marinello e Iago Luz na Unoesc tem desempenho moderado. 

As métricas reais são:
- O coeficiente de determinação R² é de 0,46, o que significa que o modelo explica cerca de 46 por cento da variação dos salários.
- O erro absoluto médio MAE é de US$ 46.294 no ano, o que representa um erro percentual médio de 39 por cento.

Limitações e considerações:
- O erro é considerado grande, pois o salário depende de fatores que o dataset não captura, como habilidades específicas, tamanho da empresa e negociação individual.
- Trata-se de uma estimativa estatística baseada em dados históricos, e não de uma garantia ou proposta salarial.

_Números sem respaldo nos dados: 0.46, 46, 39_

**Agente completo** (🔧 interpretação: explicacao · RAG: 3 trecho(s) · verificação: ok):

O modelo acerta a ordem de grandeza e as diferenças entre países, senioridades e áreas, mas cada previsão individual tem um erro típico de cerca de um quarto do salário. Ele deve ser usado como referência, não como valor exato.

Sobre as métricas reais:
- O coeficiente de determinação (R²) no teste é 0,367 (e 0,671 usando o logaritmo do salário).
- O erro absoluto médio (MAE) no teste é US$ 20.566.
- A raiz do erro quadrático médio (RMSE) no teste é US$ 35.414.
- O erro percentual mediano no teste é 25,3% (sendo 26,3% nos Estados Unidos e 24,0% fora dos Estados Unidos).
- Para comparação, prever sempre a mediana teria um erro médio (MAE) de US$ 31.116, mostrando que o modelo é bem melhor que um chute.
- O treinamento usou 53.682 vagas e o teste usou 8.000 vagas.

Limitações importantes:
- O erro é grande e a previsão é uma estimativa estatística, não uma garantia nem uma proposta salarial.
- Países com menos de 100 vagas, como o Brasil, ficam no grupo Outros países, onde o modelo não sabe diferenciá-los entre si e a previsão é pouco confiável.
