# Limitações do modelo
O modelo é confiável? Ele acerta a ordem de grandeza e as diferenças entre países, senioridades e áreas, mas cada previsão individual tem um erro típico de cerca de um quarto do salário. Deve ser usado como referência, não como valor exato.

O dataset não tem informações que pesam muito no salário: empresa, cidade, anos de experiência da pessoa, benefícios e bônus. Duas vagas com as mesmas características no dataset podem ter salários bem diferentes.

Países com poucas vagas no dataset (Espanha, Reino Unido, Suíça, Áustria e o grupo "Outros países") têm previsões menos precisas, e as medidas de erro desses países são pouco estáveis, porque há poucas vagas deles no teste.

Países com menos de 100 vagas, como o Brasil, ficam no grupo "Outros países": o modelo não sabe diferenciá-los entre si, então a previsão para eles é pouco confiável.

A senioridade não é informada em mais da metade das vagas, e o setor em quase metade. Quando o usuário não informa esses dados, o modelo usa o padrão "Não informada", que corresponde a uma mistura de níveis.

O título é lido por palavras-chave, a maioria em inglês (manager, senior, engineer...). Títulos em português são entendidos só pelas palavras mais comuns (gerente, diretor, engenheiro, desenvolvedor, júnior, estagiário).

Os salários são de 2024 a 2026 e estão em dólares. O modelo não prevê inflação nem mudanças de câmbio; previsões para anos fora dessa faixa são extrapolações.

Os casos semelhantes que o agente mostra vêm do mesmo dataset usado no treino. Eles servem para conferir se a previsão faz sentido, mas não são uma prova independente.

# Como explicar o modelo para um leigo
Pense no modelo como alguém que leu dezenas de milhares de anúncios de emprego com salário. Quando você descreve uma vaga (país, área, título), ele procura o padrão de salário de vagas parecidas e dá uma estimativa. Como cada empresa paga de um jeito, a estimativa sempre vem com uma margem de erro.
