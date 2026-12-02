"""
Dados e modelo do grupo: tudo o que é DETERMINÍSTICO (não usa o Gemini).

Dataset: Global Salary Data by Skill & Role (Kaggle) — vagas de emprego com salário anual em US$.
O agente (agente.py) decide QUANDO usar cada função; aqui fica O QUE cada uma faz:
  - prever(entrada)              -> roda o modelo .joblib (MLP treinada em treinar.py)
  - casos_semelhantes(entrada)   -> vagas reais parecidas no dataset (validação da previsão)
  - estatisticas(coluna, grupo, filtros) -> números exatos do dataset (pandas)
  - fatos_do_dataset()           -> frases com números reais para a base de conhecimento (RAG)

Retornam sempre tipos nativos (float, int, str, list, dict): numpy.int64 e NaN quebram o JSON.
"""
import json
import logging
import math
import re
import unicodedata
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

import titulo as T

log = logging.getLogger(__name__)
BASE = Path(__file__).parent
MODELO = joblib.load(BASE / "modelo" / "modelo.joblib")
METRICAS = json.loads((BASE / "modelo" / "metricas.json").read_text(encoding="utf-8"))
DF = pd.read_csv(BASE / "dados" / "dataset_legivel.csv")

TAREFA = "regressao"
ALVO = "salario_anual_usd"
CATEGORICAS = ["pais", "area", "senioridade", "setor"]     # entradas categóricas do modelo
TEXTO = ["titulo"]                                          # texto livre -> 5 indicadores dentro do Pipeline
NUMERICAS = ["ano"]                                         # entradas numéricas do modelo
ENTRADAS = CATEGORICAS + TEXTO + NUMERICAS                  # ordem das colunas que o modelo recebe
UNIDADE_ALVO = "US$ por ano"
NAO_INFORMADA, NAO_INFORMADO, OUTROS = "Não informada", "Não informado", "Outros países"
ANO_MAIS_RECENTE = int(DF["ano"].max())

# Descrição de cada atributo de entrada: o agente usa isto para extrair os valores da conversa e
# para perguntar o que falta. Os OBRIGATÓRIOS são pedidos ao usuário; os opcionais têm valor padrão.
ATRIBUTOS = {
    "pais": {"tipo": "texto", "obrigatorio": True, "descricao": "país da vaga"},
    "area": {"tipo": "texto", "obrigatorio": True, "descricao": "área (família) do cargo"},
    "titulo": {"tipo": "livre", "obrigatorio": True,
               "descricao": "título do cargo, como no anúncio (ex.: 'gerente de vendas', 'senior software engineer')"},
    "senioridade": {"tipo": "texto", "obrigatorio": False, "padrao": NAO_INFORMADA,
                    "descricao": "nível de senioridade (opcional)"},
    "setor": {"tipo": "texto", "obrigatorio": False, "padrao": NAO_INFORMADO,
              "descricao": "setor da empresa (opcional)"},
    "ano": {"tipo": "inteiro", "obrigatorio": False, "padrao": ANO_MAIS_RECENTE,
            "descricao": f"ano da vaga (opcional; padrão {ANO_MAIS_RECENTE})"},
}

if METRICAS.get("sklearn_version") != sklearn.__version__:
    log.error("ATENÇÃO: modelo salvo com scikit-learn %s, mas o servidor usa %s. Ajustem o requirements.txt.",
              METRICAS.get("sklearn_version"), sklearn.__version__)


def _norm(texto) -> str:
    """'  Estados Unidos ' e 'estados unidos' viram a mesma chave."""
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in texto if not unicodedata.combining(c)).casefold().strip()


def _nativo(v):
    """numpy.int64 -> int, numpy.float64 -> float (para virar JSON)."""
    return v.item() if hasattr(v, "item") else v


CATEGORIAS = {col: {_norm(v): _nativo(v) for v in DF[col].dropna().unique()} for col in CATEGORICAS}
for col in CATEGORICAS:                                 # o agente mostra as opções válidas
    ATRIBUTOS[col]["valores"] = sorted(str(v) for v in CATEGORIAS[col].values())

# Sinônimos comuns (além do kit): o usuário escreve "EUA", "Holanda", "Inglaterra", "dev"...
SINONIMOS = {
    "pais": {"eua": "Estados Unidos", "usa": "Estados Unidos", "us": "Estados Unidos", "america": "Estados Unidos",
             "estados unidos da america": "Estados Unidos", "united states": "Estados Unidos",
             "canada": "Canadá", "holanda": "Países Baixos", "paises baixos": "Países Baixos", "netherlands": "Países Baixos",
             "inglaterra": "Reino Unido", "uk": "Reino Unido", "gra-bretanha": "Reino Unido", "united kingdom": "Reino Unido",
             "india": "Índia", "germany": "Alemanha", "france": "França", "singapore": "Singapura", "suica": "Suíça",
             "switzerland": "Suíça", "austria": "Áustria", "spain": "Espanha", "outros": OUTROS, "outro": OUTROS},
    "senioridade": {"junior": "Júnior", "jr": "Júnior", "entry": "Júnior", "iniciante": "Júnior", "pleno": "Pleno",
                    "mid": "Pleno", "senior": "Sênior", "sr": "Sênior", "estagiario": "Estágio", "estagio": "Estágio",
                    "intern": "Estágio", "lider": "Líder", "lead": "Líder", "gerente": "Gerente", "manager": "Gerente",
                    "diretor": "Diretor", "diretora": "Diretor", "director": "Diretor", "executivo": "Executivo",
                    "c-level": "Executivo", "nao sei": NAO_INFORMADA, "nao informado": NAO_INFORMADA},
    "setor": {"nao sei": NAO_INFORMADO, "nao informada": NAO_INFORMADO, "ti": "Software e TI", "tecnologia": "Software e TI"},
    "area": {"ti": "Suporte de TI", "software": "Engenharia de software", "desenvolvimento": "Engenharia de software",
             "programacao": "Engenharia de software", "rh": "Recursos humanos", "dados": "Dados", "ciencia de dados": "Dados",
             "financeiro": "Finanças", "comercial": "Vendas", "outra": "Outras áreas", "enfermagem": "Saúde", "medicina": "Saúde", "professor": "Educação", "contabilidade": "Finanças", "advogado": "Jurídico", "motorista": "Logística",},
}
# Países do dataset agrupados em "Outros países" (menos de 100 vagas): o usuário pode citá-los em português.
PAISES_PEQUENOS = {"brasil": "Brazil", "mexico": "Mexico", "irlanda": "Ireland", "belgica": "Belgium",
                   "australia": "Australia", "filipinas": "Philippines", "nova zelandia": "New Zealand",
                   "japao": "Japan", "italia": "Italy", "portugal": "Portugal", "chile": "Chile", "colombia": "Colombia",
                   "peru": "Peru", "uruguai": "Uruguay", "africa do sul": "South Africa", "grecia": "Greece",
                   "finlandia": "Finland", "romenia": "Romania", "malasia": "Malaysia", "israel": "Israel",
                   "emirados arabes unidos": "United Arab Emirates", "arabia saudita": "Saudi Arabia", "catar": "Qatar",
                   "tailandia": "Thailand", "vietna": "Vietnam", "indonesia": "Indonesia", "taiwan": "Taiwan",
                   "hong kong": "Hong Kong", "republica tcheca": "Czechia", "luxemburgo": "Luxembourg", "oma": "Oman",
                   "iraque": "Iraq", "namibia": "Namibia", "porto rico": "Puerto Rico"}
for _ingles in DF.loc[DF["pais"] == OUTROS, "pais_original"].unique():
    PAISES_PEQUENOS.setdefault(_norm(_ingles), _ingles)

FAIXAS = {col: (float(DF[col].min()), float(DF[col].max())) for col in NUMERICAS}
COLUNAS_CONSULTA = [ALVO]                                   # colunas que estatisticas() aceita
AGRUPAMENTOS = CATEGORICAS + ["pais_original", "ano", "cargo_de_gestao"]   # agrupamentos aceitos
FILTROS = CATEGORICAS + ["pais_original", "ano", "cargo_de_gestao"]        # filtros aceitos (além do kit)

# indicadores do título calculados uma vez para o dataset (usados nos casos semelhantes e nas estatísticas)
_FLAGS = pd.DataFrame(T.flags_do_titulo(DF["titulo"]), columns=T.NOMES, index=DF.index)
DF["cargo_de_gestao"] = np.where(_FLAGS["tit_gestao"] == 1, "sim", "não")


# ---------------------------------------------------------------- PONTE: dataset legível -> modelo
# Caso 1 do kit: TODO o pré-processamento (one-hot, escala, indicadores do título) está DENTRO do
# Pipeline salvo em treinar.py. A ponte só monta o DataFrame com as colunas e a ordem do treino.
# conferir_transformacao() confere, ao iniciar o app, que isso reproduz as previsões do treino.
def para_o_modelo(entrada: dict) -> pd.DataFrame:
    """Entrada legível (dict) -> DataFrame no formato que o modelo espera."""
    return pd.DataFrame([entrada])[ENTRADAS]


def conferir_transformacao() -> dict:
    """Refaz as previsões da amostra salva no treino (modelo/amostra_conferencia.json) passando
    pela ponte para_o_modelo(). Se não baterem, a transformação está diferente da do treino."""
    arquivo = BASE / "modelo" / "amostra_conferencia.json"
    if not arquivo.exists():
        return {"ok": False, "detalhes": ["modelo/amostra_conferencia.json não existe: gerem com treinar.py"]}
    problemas = []
    for item in json.loads(arquivo.read_text(encoding="utf-8")):
        try:
            obtido = float(MODELO.predict(para_o_modelo(item["entrada"]))[0])
        except Exception as e:                     # ex.: colunas diferentes das do treino
            problemas.append(f"o modelo recusou a entrada transformada ({type(e).__name__}: {str(e)[:200]})")
            continue
        esperado = float(item["previsao_no_treino"])
        if abs(obtido - esperado) > 1e-6 * max(1.0, abs(esperado)):
            problemas.append(f"entrada {item['entrada']}: esperado {esperado}, obtido {obtido}")
    return {"ok": not problemas, "detalhes": problemas}


def faltando(entrada: dict) -> list[str]:
    """Atributos OBRIGATÓRIOS que o usuário ainda não informou."""
    return [a for a, info in ATRIBUTOS.items() if info["obrigatorio"] and entrada.get(a) in (None, "")]


def _regras_do_dominio(e: dict) -> list[str]:
    """Valores IMPOSSÍVEIS no mundo real -> erro (não prevê)."""
    erros = []
    if not 1900 <= e["ano"] <= 2100:
        erros.append(f"o ano {e['ano']} não é um ano plausível para uma vaga de emprego")
    tit = e["titulo"]
    if len(tit) < 3 or not re.search(r"[A-Za-zÀ-ÿ]{2,}", tit):
        erros.append("o título do cargo precisa ser um texto, por exemplo 'analista de dados' ou 'gerente de vendas'")
    return erros


_MILHAR = r"-?[1-9]\d{0,2}(?:\.\d{3})+(?:,\d+)?"


def _numero(valor) -> float:
    """'2025', 'em 2025', '2.025' -> float."""
    s = str(valor)
    m = re.search(_MILHAR + r"(?![\d.])|-?\d+(?:[.,]\d+)?", s)
    if not m:
        raise ValueError(valor)
    t = m.group()
    t = t.replace(".", "").replace(",", ".") if re.fullmatch(_MILHAR, t) else t.replace(",", ".")
    x = float(t)
    if not math.isfinite(x):
        raise ValueError(valor)
    return x


def _categoria(nome: str, valor) -> tuple[str | None, str | None]:
    """Encontra a categoria do dataset (com sinônimos). Devolve (categoria, alerta)."""
    chave = _norm(valor)
    achado = CATEGORIAS[nome].get(chave) or SINONIMOS.get(nome, {}).get(chave)
    if achado:
        return achado, None
    if nome == "pais" and chave in PAISES_PEQUENOS:
        ingles = PAISES_PEQUENOS[chave]
        n = int((DF["pais_original"] == ingles).sum())
        return OUTROS, (f"{valor} tem só {n} vaga(s) no dataset; o modelo trata esse país dentro do grupo "
                        f"'{OUTROS}', então a previsão é menos precisa")
    return None, None


def preparar(entrada: dict) -> tuple[dict, list[str], list[str]]:
    """Converte tipos, corrige caixa/acento/sinônimos, aplica os valores padrão e separa
    ERROS (impossível ou desconhecido) de ALERTAS (fora da faixa do treino, país com poucas vagas)."""
    pronto, erros, alertas = {}, [], []
    for nome, info in ATRIBUTOS.items():
        valor = entrada.get(nome)
        if valor in (None, "") and not info["obrigatorio"]:
            pronto[nome] = info["padrao"]
            alertas.append(f"{nome} não informado: usei o padrão '{info['padrao']}'")
            continue
        if info["tipo"] == "livre":
            pronto[nome] = str(valor).strip()[:120]
            continue
        if info["tipo"] == "texto":
            achado, alerta = _categoria(nome, valor)
            if achado is None:
                erros.append(f"{nome} '{str(valor)[:40]}' não existe no dataset. Opções: {info['valores']}")
            elif alerta:
                alertas.append(alerta)
            pronto[nome] = achado
            continue
        try:
            x = _numero(valor)
        except (TypeError, ValueError):
            erros.append(f"{nome} precisa ser um número (recebido: {str(valor)[:40]!r})")
            continue
        if not x.is_integer():
            erros.append(f"{nome} precisa ser um número inteiro (recebido: {str(valor)[:40]!r})")
            continue
        pronto[nome] = int(x)
    if erros:
        return pronto, erros, alertas
    erros += _regras_do_dominio(pronto)
    for col in NUMERICAS:
        mn, mx = FAIXAS[col]
        if not erros and not (mn <= pronto[col] <= mx):
            # A rede neural extrapola muito mal o ano (em 2090 previa ~US$ 150 por ano). Em vez de
            # extrapolar, usamos o ano mais próximo do dataset e avisamos o usuário.
            usado = int(min(max(pronto[col], mn), mx))
            alertas.append(f"{col}={pronto[col]:g} está fora da faixa do dataset ({mn:g} a {mx:g}): o modelo não sabe "
                           f"prever outros anos, então usei {usado}; a estimativa não considera inflação nem mudanças "
                           "do mercado até lá e deve ser vista com muita cautela")
            pronto[col] = usado
    return pronto, erros, alertas


def prever(entrada: dict) -> dict:
    """Roda o modelo treinado com uma entrada já preparada (use preparar() antes).
    A margem de erro usa o erro % mediano DO PAÍS no teste (além do kit): um erro de US$ 20 mil
    faz sentido nos EUA, mas não na Índia, onde o salário típico é bem menor."""
    valor = float(MODELO.predict(para_o_modelo(entrada))[0])
    do_pais = METRICAS["erro_por_pais"].get(entrada["pais"], {})
    pct = float(do_pais.get("erro_percentual_mediano", METRICAS["erro_percentual_mediano_teste"]))
    return {                                 # contas já prontas: o Gemini não deve fazer contas
        "previsao": round(valor, 0),
        "unidade": UNIDADE_ALVO,
        "previsao_mensal_aproximada": round(valor / 12, 0),
        "erro_percentual_tipico_no_pais": pct,
        "faixa_tipica_pelo_erro_do_pais": [round(valor * (1 - pct / 100), 0), round(valor * (1 + pct / 100), 0)],
        "vagas_do_pais_no_teste": int(do_pais.get("vagas_no_teste", 0)),
        "erro_medio_geral_do_modelo_MAE": float(METRICAS["mae_teste"]),
        "r2_teste": float(METRICAS["r2_teste"]),
        "r2_log_teste": float(METRICAS["r2_log_teste"]),
        "o_que_o_modelo_entendeu_do_titulo": T.descrever(entrada["titulo"]),
    }


def casos_semelhantes(entrada: dict, previsao: float | None = None, minimo: int = 5) -> dict:
    """Vagas reais parecidas: começa exigindo tudo igual e vai relaxando os critérios até ter casos suficientes."""
    flags = dict(zip(T.NOMES, T.flags_do_titulo([entrada["titulo"]])[0]))
    mesmo = {
        "país": DF["pais"] == entrada["pais"],
        "área": DF["area"] == entrada["area"],
        "senioridade": DF["senioridade"] == entrada["senioridade"],
        "setor": DF["setor"] == entrada["setor"],
        "indicadores do título": np.logical_and.reduce([_FLAGS[n] == v for n, v in flags.items()]),
    }
    tentativas = [["país", "área", "senioridade", "setor", "indicadores do título"],
                  ["país", "área", "senioridade", "indicadores do título"],
                  ["país", "área", "indicadores do título"],
                  ["país", "área", "senioridade"],
                  ["país", "área"],
                  ["país"]]
    for criterios in tentativas:
        base = DF[np.logical_and.reduce([mesmo[c] for c in criterios])]
        if len(base) >= minimo:
            break
    reais = base[ALVO]
    p10, p90 = float(reais.quantile(0.10)), float(reais.quantile(0.90))
    mediana = float(reais.median())
    exemplos = base.sample(n=min(5, len(base)), random_state=42)[["titulo", "pais_original", "senioridade", "ano", ALVO]]
    resultado = {
        "criterios_usados": criterios,
        "quantidade_de_casos": int(len(base)),
        "mediana_real_dos_casos": round(mediana, 0),
        "media_real_dos_casos": round(float(reais.mean()), 0),
        "faixa_central_80_porcento": [round(p10, 0), round(p90, 0)],
        "faixa_central_explicacao": "80% das vagas semelhantes ficam nesta faixa (do percentil 10 ao percentil 90)",
        "exemplos": json.loads(exemplos.to_json(orient="records", force_ascii=False)),
        "observacao": "os casos vêm do mesmo dataset usado no treino: a comparação é indicativa, não uma prova",
    }
    if previsao is not None and mediana:
        resultado["diferenca_vs_mediana"] = round(previsao - mediana, 0)
        resultado["diferenca_percentual_vs_mediana"] = round(100 * (previsao - mediana) / mediana, 1)
        resultado["previsao_dentro_da_faixa_central"] = bool(p10 <= previsao <= p90)
    return resultado


def _aplicar_filtros(filtros: dict | None) -> tuple[pd.DataFrame, dict, list[str]]:
    """Filtros de igualdade (ex.: {"pais": "Canadá", "area": "Dados"}), com os mesmos sinônimos da previsão."""
    base, usados, avisos = DF, {}, []
    for col, valor in (filtros or {}).items():
        if col not in FILTROS or valor in (None, ""):
            continue
        if col == "pais" and _norm(valor) in PAISES_PEQUENOS:      # Brasil -> só as vagas do Brasil
            col, achado = "pais_original", PAISES_PEQUENOS[_norm(valor)]
        elif col in CATEGORICAS:
            achado, _ = _categoria(col, valor)
        elif col == "ano":
            try:
                achado = int(_numero(valor))
            except ValueError:
                achado = None
        elif col == "pais_original":
            achado = PAISES_PEQUENOS.get(_norm(valor), str(valor))
        else:
            achado = "sim" if _norm(valor) in ("sim", "s", "true", "1") else "não"
        if achado is None:
            avisos.append(f"filtro ignorado: {col}='{valor}' não existe no dataset")
            continue
        base = base[base[col] == achado]
        usados[col] = achado
    return base, usados, avisos


# nomes em português no CONTEXTO: o Gemini entendia mal "median"/"mean" (respondeu "o contexto não traz a mediana")
NOMES_PT = {"count": "vagas", "mean": "media", "median": "mediana", "min": "minimo", "max": "maximo"}


def estatisticas(coluna: str, agrupar_por: str = "", filtros: dict | None = None) -> dict:
    """Estatísticas REAIS (contagem, média, mediana, mín., máx.) do salário, opcionalmente
    filtradas (além do kit) e por grupo (ordenado da maior para a menor mediana)."""
    if coluna not in COLUNAS_CONSULTA:
        return {"erro": f"coluna inválida; opções: {COLUNAS_CONSULTA}"}
    if agrupar_por and agrupar_por not in AGRUPAMENTOS:
        return {"erro": f"agrupamento inválido; opções: {AGRUPAMENTOS}"}
    base, usados, avisos = _aplicar_filtros(filtros)
    saida = {"coluna": coluna, "unidade": UNIDADE_ALVO, "filtros_aplicados": usados,
             "vagas_consideradas": int(len(base)), "total_de_vagas_no_dataset": int(len(DF))}
    if avisos:
        saida["avisos"] = avisos
    if base.empty:
        saida["erro"] = "nenhuma vaga com esses filtros"
        return saida
    resumo = ["count", "mean", "median", "min", "max"]
    if agrupar_por:
        tabela = (base.groupby(agrupar_por)[coluna].agg(resumo).round(0)
                  .sort_values("median", ascending=False).reset_index())
        tabela["percentual_das_vagas"] = (100 * tabela["count"] / len(base)).round(1)
        # grupos com pouquíssimas vagas não entram no ranking (1 vaga não diz qual área "paga mais")
        minimo = 10 if len(base) >= 1000 else 3
        poucas = tabela[tabela["count"] < minimo]
        tabela = tabela.rename(columns=NOMES_PT)
        poucas = poucas.rename(columns=NOMES_PT)
        saida["por_grupo"] = json.loads(tabela[tabela["vagas"] >= minimo].head(30).to_json(orient="records", force_ascii=False))
        saida["ordem"] = "da maior para a menor mediana"
        if len(poucas):
            saida["grupos_fora_do_ranking_por_terem_poucas_vagas"] = json.loads(
                poucas.head(15).to_json(orient="records", force_ascii=False))
            saida["regra_do_ranking"] = f"só entram no ranking grupos com pelo menos {minimo} vagas"
        return saida
    serie = base[coluna].agg(resumo).round(0)
    saida["resumo_salario_anual_usd"] = {NOMES_PT[k]: (None if pd.isna(v) else float(v)) for k, v in serie.items()}
    filtro_txt = (" com " + ", ".join(f"{k} = {v}" for k, v in usados.items())) if usados else " do dataset"
    saida["resumo_em_texto"] = (f"Nas {int(serie['count'])} vagas{filtro_txt}, o salário anual MEDIANO é US$ {serie['median']:.0f} "
                                f"e o salário anual MÉDIO é US$ {serie['mean']:.0f} (mínimo US$ {serie['min']:.0f}, "
                                f"máximo US$ {serie['max']:.0f}).")
    return saida


def fatos_do_dataset() -> list[str]:
    """Frases com números reais, geradas do CSV e das métricas, para a base de conhecimento do RAG."""
    m = METRICAS
    s = DF[ALVO]
    fatos = [
        f"O dataset tem {len(DF)} vagas de emprego (após a limpeza), de {DF['pais_original'].nunique()} países, "
        f"publicadas entre {int(DF['ano'].min())} e {int(DF['ano'].max())}. A coluna-alvo é o salário anual em US$.",
        f"Salário anual em US$ no dataset inteiro: mediana {s.median():.0f}, média {s.mean():.0f}, "
        f"mínimo {s.min():.0f} e máximo {s.max():.0f}.",
        f"Desempenho do modelo no teste ({m['vagas_teste']} vagas com a distribuição real de países): "
        f"R² = {m['r2_teste']}; R² na escala log = {m['r2_log_teste']}; MAE = {m['mae_teste']:.0f} US$ por ano; "
        f"erro percentual mediano = {m['erro_percentual_mediano_teste']}% "
        f"(EUA {m['erro_percentual_mediano_eua']}%, fora dos EUA {m['erro_percentual_mediano_fora_dos_eua']}%). "
        f"Um chute pela mediana teria MAE de {m['baseline_mae_mediana']:.0f}.",
        "Erro do modelo por país no teste: " + "; ".join(
            f"{p}: erro % mediano {v['erro_percentual_mediano']}% e MAE {v['mae']:.0f} ({v['vagas_no_teste']} vagas)"
            for p, v in m["erro_por_pais"].items()) + ".",
    ]
    cont = DF["pais"].value_counts()
    fatos.append("Quantidade de vagas por país: " + "; ".join(
        f"{p}: {n} ({100 * n / len(DF):.1f}%)" for p, n in cont.items()) + ".")
    for col, rot, pergunta in [
            ("pais", "país", "Qual país paga mais e qual paga menos?"),
            ("area", "área", "Qual área (cargo) paga mais e qual paga menos?"),
            ("senioridade", "senioridade", "Quanto a senioridade (júnior, pleno, sênior, gerente, diretor) muda o salário?"),
            ("setor", "setor", "Qual setor de empresa paga mais?"),
            ("ano", "ano", "Os salários mudaram de um ano para o outro?"),
            ("cargo_de_gestao", "cargo de gestão (título com gerente, diretor etc.)", "Cargos de gestão ganham mais?")]:
        g = DF.groupby(col)[ALVO].agg(["median", "count"]).sort_values("median", ascending=False)
        fatos.append(f"{pergunta} Salário anual mediano por {rot}, do maior para o menor: " + "; ".join(
            f"{k}: {v['median']:.0f} ({int(v['count'])} vagas)" for k, v in g.iterrows()) + ".")
    for col, rot in [("senioridade", "a senioridade"), ("setor", "o setor")]:
        n = int((DF[col].isin([NAO_INFORMADA, NAO_INFORMADO])).sum())
        fatos.append(f"Dados faltantes: {n} vagas ({100 * n / len(DF):.1f}%) não informam {rot}.")
    return fatos


_conferencia = conferir_transformacao()
if not _conferencia["ok"]:
    log.error("ATENÇÃO: a ponte para_o_modelo() NÃO reproduz o treino: %s", _conferencia["detalhes"][:3])
