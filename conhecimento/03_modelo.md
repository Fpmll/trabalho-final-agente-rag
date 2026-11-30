# Sobre o modelo
O modelo usado pelo agente é uma rede neural MLP (MLPRegressor do scikit-learn) com duas camadas ocultas de 128 e 64 neurônios, ativação tanh e regularização alpha = 0,01. Ela prevê o logaritmo do salário, que depois volta para dólares.

O modelo está dentro de um Pipeline completo: o OneHotEncoder transforma país, área, senioridade e setor em colunas 0/1; o título vira cinco indicadores 0/1 (sênior, gestão, engenharia, júnior, meio período); o StandardScaler padroniza os indicadores e o ano. Assim o modelo recebe os dados legíveis e faz todo o pré-processamento sozinho.

Entradas do modelo: país, área do cargo, título do cargo, senioridade, setor e ano. País, área e título são obrigatórios para uma previsão; senioridade, setor e ano são opcionais e, se o usuário não informar, o agente usa "Não informada", "Não informado" e o ano mais recente.

Por que a MLP? No trabalho anterior comparamos Regressão Linear, KNN e MLP com GridSearchCV e validação cruzada de 5 dobras. A MLP teve o menor erro geral (MAE) no teste, porque consegue combinar efeitos (por exemplo, ser gerente pesa diferente em cada país). Os hiperparâmetros da rede foram os escolhidos pelo GridSearchCV no notebook do trabalho final.

Como interpretar o MAE: é o erro médio, em dólares, entre o salário previsto e o real no teste. O erro percentual mediano diz que metade das vagas tem erro abaixo desse percentual do salário real.

Como interpretar o R²: é a parte da variação dos salários que o modelo explica. Um R² perto de 0,4 em dólares parece baixo, mas o R² em escala log, que é a escala em que o modelo foi treinado, é bem maior. O R² em dólares é puxado para baixo pelos poucos salários muito altos.

O modelo é bem melhor que um chute: prever sempre a mediana dos salários teria um erro médio (MAE) muito maior que o do modelo.

A margem de erro da previsão usa o erro percentual mediano do país da vaga, medido no teste: o erro típico na Índia é diferente do erro típico na Suíça.

# Melhorias do trabalho final
Melhoria 1, balanceamento por país (feedback do professor): mais de 50% das vagas eram dos Estados Unidos, e o modelo aprendia principalmente o mercado americano, errando mais nos outros países e superestimando os salários deles. No treino, limitamos as vagas dos Estados Unidos ao número de vagas do Canadá (o 2º maior país) e mantivemos todas as vagas dos outros países.

Melhoria 2, filtro de salários atípicos por país: retiramos do treino as vagas com salário muito fora da faixa normal do próprio país (regra do IQR no log do salário: abaixo de Q1 − 1,5·IQR ou acima de Q3 + 1,5·IQR). São, em geral, anúncios com salário mensal ou por hora registrado como anual. O filtro é calculado por país porque um salário normal na Índia seria absurdo nos Estados Unidos.

O filtro e o balanceamento foram aplicados só no treino. O teste de 8.000 vagas foi separado antes, com a distribuição real de países e sem filtro, para a avaliação ser justa.

Resultado das melhorias (notebook do trabalho final, mesmo teste para todos os cenários): o erro percentual fora dos EUA caiu nos três modelos, e a tendência de superestimar os salários dos outros países praticamente desapareceu. O custo foi um pequeno aumento do erro nas vagas dos Estados Unidos.

Atributos: o enunciado permite retreinar com até 8 atributos. Usamos 6 atributos do dataset (país, área, senioridade, setor, título e ano), porque são informações que uma pessoa sabe dizer sobre uma vaga. Com eles o erro ficou praticamente igual ao do modelo com 22 atributos do trabalho anterior; os indicadores de habilidades (Excel, Python, SQL...) quase não ajudavam.
