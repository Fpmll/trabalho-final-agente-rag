# 💼 Assistente de Salários — Agente com RAG + modelo de Machine Learning

Trabalho Final de Aprendizado de Máquina (UNOESC 2026/2) — **Felipe Marinello (407496) e Iago Luz (418075)**.

Agente conversacional que responde perguntas sobre um dataset de **~98 mil vagas de emprego de 45 países (2024–2026)** e **estima o salário anual (US$)** de uma vaga com o modelo de ML do nosso Trabalho Prático (Trilha 2 — Regressão). O Gemini (`gemini-3.5-flash-lite`, plano gratuito) só **interpreta** a pergunta e **redige** a resposta; buscar os dados, rodar o modelo e conferir os números é código nosso.

- **App publicado:** https://agente-salarios-ml.onrender.com (abra `/saude` antes para "acordar" o servidor)
- **Dataset:** [Global Salary Data by Skill & Role](https://www.kaggle.com/datasets/harshitkz/skill-salary-percentiles-global) (Fliar Research, Kaggle, CC BY-NC-SA 4.0)

## Como o agente funciona

```
mensagem do usuário
   ├─1─ INTERPRETAR  (Gemini → JSON)  intenção (dados | previsão | explicação | fora do escopo)
   │                                  + atributos da vaga citados na conversa + consulta (coluna, grupo, FILTROS) + busca
   ├─2─ RECUPERAR    (código)         RAG: trechos da base de conhecimento (TF-IDF) + estatísticas exatas do CSV (pandas)
   ├─3─ PREVER       (código)         falta país/área/título? → pergunta  ·  valida (sinônimos, país pequeno, ano fora da faixa)
   │                                  → para_o_modelo() → modelo .joblib → margem de erro do país → vagas reais semelhantes
   ├─4─ GERAR        (Gemini)         escreve a resposta usando SÓ o CONTEXTO das etapas 2 e 3
   └─5─ VERIFICAR    (código)         todo número da resposta está no CONTEXTO? se não: refaz 1 vez ou avisa
```

Cada resposta mostra as etapas usadas (🔧), e o log do servidor registra as etapas de cada pergunta.

## O modelo

| | |
|---|---|
| Algoritmo | MLP (`MLPRegressor`, camadas 128 e 64, tanh, alpha = 0,01), alvo em **log** (`TransformedTargetRegressor`) |
| Entradas (6 atributos do dataset) | país, área do cargo, **título** (vira 5 indicadores dentro do Pipeline), senioridade, setor e ano |
| Obrigatórias para prever | país, área e título — senioridade, setor e ano são opcionais (valor padrão + alerta) |
| Pré-processamento | **dentro** do Pipeline salvo: OneHotEncoder, indicadores do título (`titulo.py`) e StandardScaler |
| Melhorias do feedback | treino **balanceado por país** (EUA limitado ao tamanho do Canadá) + **filtro de salários atípicos por país** (IQR, só no treino) |
| Avaliação | teste fixo de 8.000 vagas com a distribuição real de países (sem balancear nem filtrar) |

As métricas reais ficam em `modelo/metricas.json` (R², R² em log, MAE, RMSE, erro % mediano geral, nos EUA, fora dos EUA e **por país**). O estudo completo (GridSearchCV dos 3 modelos, comparação antes × depois das melhorias, estudo com 3 sorteios) está no notebook `trabalho_final_ml.ipynb` do grupo.

## Como rodar

Python 3.13 (o mesmo do Render).

```bash
python -m venv .venv
.venv\Scripts\activate                 # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python preparar_dados.py               # CSV original do Kaggle -> dados/dataset_legivel.csv (já vem pronto)
python treinar.py                      # gera modelo/modelo.joblib, metricas.json e amostra_conferencia.json
python testar_sem_api.py               # testes sem gastar cota do Gemini (tem que terminar com TODOS OS TESTES PASSARAM)
python conferir.py                     # "gabarito": estatísticas do CSV e previsões do modelo
copy .env.example .env                 # e coloque GEMINI_API_KEY=... (nunca suba o .env)
python app.py                          # http://localhost:5000
python testar_bateria.py               # simula a bateria de 12 testes (gasta cota; salva testes/bateria_resultado.md)
python comparar_sem_rag.py             # mesmas perguntas com e sem RAG (para o relatório)
```

Deploy no Render: build `pip install -r requirements.txt`, start `gunicorn app:app --workers 1 --threads 4 --timeout 120`, variáveis `GEMINI_API_KEY` e `PYTHON_VERSION=3.13.17`.

## Arquivos

```
app.py                 servidor Flask (página + /api/chat + /saude), limites de mensagens
agente.py              pipeline das 5 etapas
ferramentas.py         dataset, ponte para o modelo, validação, previsão, casos semelhantes, estatísticas, fatos
recuperacao.py         RAG com TF-IDF
titulo.py              título da vaga -> indicadores 0/1 (usado DENTRO do Pipeline salvo)
preparar_dados.py      limpeza do CSV original -> dataset legível em português
treinar.py             treino do modelo com balanceamento + filtro, métricas e amostra de conferência
conhecimento/          base de conhecimento (dataset, análise exploratória, modelo, limitações)
prompts/               instruções da etapa 1 (interpretar) e da etapa 4 (responder)
dados/                 dataset_legivel.csv + original/ (CSV do Kaggle)
modelo/                modelo.joblib + metricas.json + amostra_conferencia.json
static/index.html      página de chat
testar_sem_api.py      testes automáticos sem a API
testar_bateria.py      bateria de 12+ perguntas com o Gemini
```

## O que mudamos em relação ao kit

**Modelo e dados**
- Trocamos o exemplo de aluguel pelo nosso dataset de salários: `preparar_dados.py` refaz a limpeza do Trabalho Prático e gera um dataset legível **em português** (países, áreas, senioridades e setores traduzidos; faltantes viram "Não informada/o").
- Aplicamos o feedback do professor no treino (`treinar.py`): **balanceamento por país** e **filtro de salários atípicos por país**, avaliados num teste fixo com a distribuição real.
- **Título da vaga em texto livre** como entrada: `titulo.py` transforma o título em 5 indicadores (gestão, sênior, júnior, engenharia, meio período) **dentro do Pipeline**, com palavras em inglês e em português.
- **Atributos obrigatórios × opcionais:** o agente só pergunta o que é essencial (país, área, título); senioridade, setor e ano usam um valor padrão e o agente avisa que usou.

**Previsão mais honesta**
- **Margem de erro por país:** em vez de ± MAE global (US$ 20 mil não faz sentido na Índia), a faixa usa o erro % mediano **do país** medido no teste (`metricas.json → erro_por_pais`).
- **Casos semelhantes com critérios que relaxam:** começa exigindo país, área, senioridade, setor e indicadores do título iguais e vai relaxando até ter pelo menos 5 vagas; compara com a **mediana** e a **faixa central de 80%** (salários têm valores extremos).
- **Ano fora da faixa não é extrapolado:** a rede previa ~US$ 150 para 2090; agora usa o ano mais próximo do dataset e alerta.
- **Países pequenos e sinônimos:** "EUA", "Holanda", "Inglaterra" são reconhecidos; países com < 100 vagas (ex.: Brasil) são aceitos e tratados como "Outros países", com alerta.
- Mostra o que o modelo "entendeu" do título e o salário mensal aproximado.

**Consultas novas (RAG/estatísticas)**
- **Filtros** na etapa 1 (país, área, senioridade, setor, ano, cargo de gestão e país exato): "qual área paga mais no Canadá?", "salário mediano de seniores na França".
- Ranking por **mediana**, com percentual de vagas de cada grupo e **grupos com poucas vagas fora do ranking** (1 vaga não diz qual área "paga mais").
- Fatos gerados do CSV escritos com as perguntas que as pessoas fazem ("Qual país paga mais?"), o que melhorou a busca TF-IDF.
- Base de conhecimento dividida em 4 arquivos com trechos curtos e autoexplicativos.

**Interface e testes**
- **Botão "RAG: ligado/desligado"** na página (para a demonstração): com o RAG desligado, a MESMA pergunta vai ao Gemini só com a persona (`agente.responder_sem_rag`), a resposta aparece numa bolha amarela "SEM RAG" e a etapa 5 roda mesmo assim, apontando os números sem respaldo nos dados. Essas respostas não entram no histórico da conversa.
- Página de chat no estilo de app de mensagens: bolhas, horário, "digitando...", aviso de "acordando o servidor", sugestões clicáveis e etapas 🔧 em destaque.
- `testar_sem_api.py` reescrito com **asserts** (ponte, validação, erros de domínio, filtros, RAG, verificação).
- `testar_bateria.py`: simula as categorias da bateria do professor e salva o resultado para o relatório.
- Prompt de interpretação com regra explícita para separar "dados" (grupos) de "previsão" (uma vaga), corrigida depois dos testes.

## Divisão do trabalho

- **Felipe Marinello:** aplicou as melhorias pedidas pelo professor no modelo (balanceamento por país e filtro de salários atípicos) e treinou o modelo final (`treinar.py`); adaptou o kit ao dataset de salários (`preparar_dados.py`, `ferramentas.py`, `agente.py`, prompts e base de conhecimento); criou a página de chat e o botão de comparação com × sem RAG; publicou o app no Render; e escreveu o relatório.
- **Iago Luz:** acrescentou os sinônimos de área com o teste correspondente (`ferramentas.py`, `testar_sem_api.py`); escreveu o trecho "Como usar o assistente" da base de conhecimento (`conhecimento/05_como_usar.md`); criou a chave reserva do Gemini para a apresentação; e testou o app publicado.
- **Os dois:** revisaram as respostas da bateria de testes (`testes/bateria_resultado.md`) e prepararam juntos a demonstração e a arguição. O uso de ferramentas de IA no trabalho está descrito na declaração do relatório.
