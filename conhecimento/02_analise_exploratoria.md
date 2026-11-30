# Principais achados da análise exploratória
O salário tem distribuição assimétrica à direita: a maioria das vagas paga salários moderados e poucas vagas pagam salários muito altos. Por isso a mediana é uma medida mais representativa que a média, e o modelo foi treinado com o logaritmo do salário.

Por que usamos o logaritmo do salário? Na escala log, uma diferença de 10% pesa igual para um salário de US$ 10 mil e para um de US$ 200 mil. Sem o log, o modelo se preocuparia quase só com os salários altos. A previsão volta para dólares no final (função inversa).

Qual variável mais influencia o salário? O país é o fator que mais influencia e separa os salários; depois vêm a senioridade e o cargo ser de gestão, e então a área do cargo. O setor e o ano têm efeito menor.

O país é o fator que mais separa os salários. A Suíça e os Estados Unidos têm as maiores medianas; a Índia tem salários muito menores que os demais países, em dólares.

Os Estados Unidos concentram mais da metade das vagas do dataset. Esse desequilíbrio foi apontado pelo professor e tratado no trabalho final com o balanceamento por país.

A senioridade tem efeito forte e esperado: Executivo e Diretor têm as maiores medianas, e Estágio e Júnior, as menores. A ordem segue a hierarquia dos cargos.

Cargos de gestão (título com gerente, diretor, head, chief) pagam bem mais que os demais: o indicador de gestão no título é uma das variáveis mais úteis do modelo.

A área também importa: Produto, Operações e Dados estão entre as áreas com maiores medianas; Logística, Administrativo e Varejo e hotelaria, entre as menores.

O título do anúncio traz informação que as colunas não trazem. Por exemplo, um cargo pode estar na área "Saúde" e ter o título "Director of Nursing", que indica um cargo de gestão. Por isso criamos indicadores a partir de palavras do título (sênior, gestão, engenharia, júnior, meio período).

As variáveis numéricas do trabalho anterior (quantidade de habilidades, indicadores de habilidades como Excel, Python e SQL, tamanho do título) tiveram correlação fraca com o salário, quando vistas uma a uma.

Mesmo com todas as variáveis, sobra muita variação que o dataset não explica: empresa, cidade, experiência individual e benefícios não estão nos dados. Isso limita a precisão de qualquer modelo.
