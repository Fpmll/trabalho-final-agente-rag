"""
Transforma o TÍTULO da vaga (texto livre) em indicadores 0/1, como no trabalho anterior (colunas tit_*).

Fica num módulo próprio porque é usado DENTRO do Pipeline salvo (FunctionTransformer): o joblib guarda
uma referência a esta função, então o app precisa conseguir importar `titulo.flags_do_titulo`.

Os padrões em inglês são os do trabalho anterior (os títulos do dataset estão em inglês). Acrescentamos
equivalentes em português para o agente entender títulos digitados pelo usuário ("gerente de vendas").
"""
import re
import unicodedata

import numpy as np
import pandas as pd

PADROES = {
    "tit_senior": r"\b(?:senior|sr\.?|lead|principal|staff|senior|lider|especialista)\b",
    "tit_gestao": r"\b(?:manager|director|head|vp|chief|president|gerente|diretor|diretora|chefe|coordenador|coordenadora|presidente|ceo|cto|cfo)\b",
    "tit_engenheiro": r"\b(?:engineer|developer|architect|scientist|engenheiro|engenheira|desenvolvedor|desenvolvedora|programador|programadora|arquiteto|arquiteta|cientista)\b",
    "tit_junior": r"\b(?:junior|jr\.?|assistant|intern|trainee|apprentice|assistente|estagiario|estagiaria|aprendiz|auxiliar)\b",
    "tit_meio_periodo": r"\b(?:part[- ]time|temporary|seasonal|meio periodo|temporario|temporaria)\b",
}
NOMES = list(PADROES)


def _sem_acento(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def flags_do_titulo(X) -> np.ndarray:
    """Recebe uma coluna de títulos (DataFrame de 1 coluna, Series ou array) e devolve uma matriz 0/1."""
    serie = pd.Series(np.asarray(X).ravel()).fillna("").map(_sem_acento)
    return np.column_stack([serie.str.contains(p, regex=True).astype(int).to_numpy() for p in PADROES.values()])


def nomes_das_flags(transformer=None, entrada=None):
    """Nomes das colunas geradas (para o get_feature_names_out do Pipeline)."""
    return np.array(NOMES, dtype=object)


def descrever(titulo: str) -> dict:
    """Mostra ao usuário o que o modelo 'entendeu' do título (ex.: {'gestão': True, ...})."""
    flags = flags_do_titulo([titulo])[0]
    rotulos = {"tit_senior": "sênior/líder", "tit_gestao": "gestão", "tit_engenheiro": "engenharia/desenvolvimento",
               "tit_junior": "júnior/assistente/estágio", "tit_meio_periodo": "meio período/temporário"}
    return {rotulos[n]: bool(v) for n, v in zip(NOMES, flags)}
