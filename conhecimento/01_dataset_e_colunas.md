# Sobre o dataset
O dataset é o Global Salary Data by Skill & Role, publicado no Kaggle pela Fliar Research (licença CC BY-NC-SA 4.0). Cada linha é uma vaga de emprego real anunciada entre 2024 e 2026, com o país, a área do cargo, a senioridade, o setor da empresa, o título do anúncio e o salário anual convertido para dólares americanos (US$).

O objetivo do trabalho é de regressão: prever o salário anual em US$ de uma vaga a partir das suas características. Escolhemos a Trilha 2 (regressão) porque o alvo, o salário, é um número contínuo.

O salário de cada vaga é o ponto médio da faixa salarial anunciada (salary_mid_usd). Quando o anúncio trazia o salário por hora ou por mês, a fonte já o converteu para valor anual.

# Descrição das colunas do dataset legível
- pais: país da vaga. Países com menos de 100 vagas foram agrupados em "Outros países" (por exemplo Brasil, México, Irlanda e Bélgica).
- pais_original: o país exato da vaga, inclusive os que estão dentro de "Outros países".
- area: a família do cargo (por exemplo Saúde, Vendas, Engenharia de software, Dados, Finanças). "Outras áreas" reúne cargos que a fonte não classificou.
- senioridade: Estágio, Júnior, Pleno, Sênior, Líder, Gerente, Diretor ou Executivo. A maioria das vagas não informa a senioridade ("Não informada").
- setor: o setor da empresa (por exemplo Saúde e farmacêutico, Software e TI, Bancos, finanças e contabilidade). Quase metade das vagas não informa o setor ("Não informado").
- titulo: o título do cargo como aparece no anúncio, em inglês na maioria das vagas.
- ano: ano em que a vaga foi publicada (2024, 2025 ou 2026).
- salario_anual_usd: salário anual em dólares americanos. É o alvo do modelo.
- cargo_de_gestao: "sim" quando o título contém palavras como manager, director, head, chief ou president (gerente, diretor, chefe).

# Limpeza dos dados
Removemos as re-publicações do mesmo anúncio (mesmo posting_id), mantendo só a primeira ocorrência.

Removemos salários abaixo de US$ 1.000 por ano, que são implausíveis e provavelmente vêm de valores mensais ou por hora mal convertidos.

Removemos as colunas salary_min_usd, salary_max_usd e salary_mid_local, porque elas praticamente contêm a resposta (vazamento de dados): o modelo "colaria" o salário em vez de aprender.

Os valores faltantes de senioridade e setor não foram apagados: viraram a categoria "Não informada" ou "Não informado", porque apagar essas vagas jogaria fora mais da metade da base.
