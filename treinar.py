"""
Treina o modelo do agente (salário anual em US$) com as melhorias do trabalho final:

  1. teste fixo de 8.000 vagas, separado ANTES de tudo, com a distribuição real de países;
  2. balanceamento por país (feedback do professor): as vagas dos EUA no treino são limitadas ao número
     de vagas do Canadá (2º maior país), mantendo todas as vagas dos outros países;
  3. filtro de salários atípicos POR PAÍS (só no treino): fora de [Q1 - 1,5·IQR, Q3 + 1,5·IQR] do log do salário;
  4. subconjunto de atributos de entrada (o enunciado permite até 8): país, área, senioridade, setor,
     título da vaga (vira 5 indicadores dentro do Pipeline) e ano;
  5. MLP com os hiperparâmetros escolhidos pelo GridSearchCV (5 dobras) no notebook trabalho_final_ml.ipynb,
     dentro de um Pipeline completo (pré-processamento + modelo) e com o alvo em log.

    python preparar_dados.py   (só se o dataset legível ainda não existir)
    python treinar.py

Gera: modelo/modelo.joblib, modelo/metricas.json e modelo/amostra_conferencia.json.
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from titulo import flags_do_titulo, nomes_das_flags

SEED = 42
BASE = Path(__file__).parent
ALVO = "salario_anual_usd"
CATEGORICAS = ["pais", "area", "senioridade", "setor"]
TEXTO = ["titulo"]
NUMERICAS = ["ano"]
ENTRADAS = CATEGORICAS + TEXTO + NUMERICAS

df = pd.read_csv(BASE / "dados" / "dataset_legivel.csv")

# 1) teste fixo com a distribuição real de países
resto, teste = train_test_split(df, test_size=8_000, stratify=df["pais"], random_state=SEED)

# 2) balanceamento: EUA limitado ao tamanho do Canadá, todos os outros países mantidos
limite = int((resto["pais"] == "Canadá").sum())
treino = pd.concat([resto[resto["pais"] == "Estados Unidos"].sample(n=limite, random_state=SEED),
                    resto[resto["pais"] != "Estados Unidos"]])

# 3) filtro de salários atípicos por país (só no treino)
log_sal = np.log(treino[ALVO])
quartis = log_sal.groupby(treino["pais"]).quantile([0.25, 0.75]).unstack()
q1, q3 = treino["pais"].map(quartis[0.25]), treino["pais"].map(quartis[0.75])
antes = len(treino)
treino = treino[(log_sal >= q1 - 1.5 * (q3 - q1)) & (log_sal <= q3 + 1.5 * (q3 - q1))]
print(f"treino: {antes:,} vagas após o balanceamento -> {len(treino):,} após o filtro | teste: {len(teste):,}")

# 4-5) Pipeline completo: o .joblib recebe os dados LEGÍVEIS e faz todo o pré-processamento
prep = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False), CATEGORICAS),
    ("titulo", Pipeline([("flags", FunctionTransformer(flags_do_titulo, feature_names_out=nomes_das_flags)),
                         ("escala", StandardScaler())]), TEXTO),
    ("num", StandardScaler(), NUMERICAS),
])
mlp = MLPRegressor(hidden_layer_sizes=(128, 64), activation="tanh", alpha=0.01, max_iter=1000,
                   early_stopping=True, n_iter_no_change=20, random_state=SEED)
modelo = TransformedTargetRegressor(regressor=Pipeline([("prep", prep), ("modelo", mlp)]),
                                    func=np.log1p, inverse_func=np.expm1)
modelo.fit(treino[ENTRADAS], treino[ALVO])

# métricas no teste comum (distribuição real, sem filtro)
prev = modelo.predict(teste[ENTRADAS])
real = teste[ALVO].to_numpy()
erro_pct = np.abs(real - prev) / real * 100
eua = (teste["pais"] == "Estados Unidos").to_numpy()
por_pais = (pd.DataFrame({"pais": teste["pais"].to_numpy(), "erro": np.abs(real - prev), "erro_pct": erro_pct})
            .groupby("pais").agg(vagas_no_teste=("erro", "size"), mae=("erro", "mean"), erro_percentual_mediano=("erro_pct", "median"))
            .round(1).sort_values("vagas_no_teste", ascending=False))
metricas = {
    "modelo": "MLP (128, 64 neurônios, tanh, alpha=0,01) com alvo em log; treino balanceado por país e sem salários atípicos",
    "r2_teste": round(float(r2_score(real, prev)), 3),
    "r2_log_teste": round(float(r2_score(np.log1p(real), np.log1p(prev))), 3),
    "mae_teste": round(float(mean_absolute_error(real, prev)), 2),
    "rmse_teste": round(float(np.sqrt(mean_squared_error(real, prev))), 2),
    "erro_percentual_mediano_teste": round(float(np.median(erro_pct)), 1),
    "erro_percentual_mediano_eua": round(float(np.median(erro_pct[eua])), 1),
    "erro_percentual_mediano_fora_dos_eua": round(float(np.median(erro_pct[~eua])), 1),
    "baseline_mae_mediana": round(float(mean_absolute_error(real, np.full(len(real), treino[ALVO].median()))), 2),
    "vagas_treino": int(len(treino)),
    "vagas_teste": int(len(teste)),
    "erro_por_pais": {p: {k: (int(v) if k == "vagas_no_teste" else float(v)) for k, v in linha.items()}
                      for p, linha in por_pais.iterrows()},
    "sklearn_version": sklearn.__version__,
}

(BASE / "modelo").mkdir(exist_ok=True)
joblib.dump(modelo, BASE / "modelo" / "modelo.joblib")
amostra = [{"entrada": {k: (v.item() if hasattr(v, "item") else v) for k, v in linha.items()},
            "previsao_no_treino": float(p)}
           for (_, linha), p in zip(teste[ENTRADAS].head(5).iterrows(), modelo.predict(teste[ENTRADAS].head(5)))]
(BASE / "modelo" / "amostra_conferencia.json").write_text(json.dumps(amostra, ensure_ascii=False, indent=1), encoding="utf-8")
(BASE / "modelo" / "metricas.json").write_text(json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in metricas.items() if k != "erro_por_pais"}, ensure_ascii=False, indent=1))
print(por_pais.to_string())
