"""
Comparação para o relatório: as MESMAS perguntas respondidas
  (a) pelo Gemini "puro", só com a persona (sem RAG, sem modelo, sem verificação), e
  (b) pelo agente completo.

    python comparar_sem_rag.py            (usa a chave do .env; gasta ~3 chamadas por pergunta)

Salva o resultado em testes/comparacao_rag.md. Também roda a VERIFICAÇÃO (etapa 5) na resposta sem RAG,
contra o mesmo contexto que o agente usou, para contar quantos números dela não conferem com o dataset.
"""
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
from google.genai import types  # noqa: E402

import agente  # noqa: E402
import ferramentas as F  # noqa: E402

PERGUNTAS = [
    "Qual país tem o salário mediano mais alto?",
    "Qual o salário médio das vagas do dataset?",
    "Quanto ganha um gerente de vendas no Canadá?",
    "O que mais influencia o salário de uma vaga?",
    "Esse modelo é confiável?",
]

linhas = ["# Comparação: Gemini sem RAG × agente completo (gerada por comparar_sem_rag.py)\n"]
for p in PERGUNTAS:
    puro = agente._gemini(agente.INSTRUCOES, [types.Content(role="user", parts=[types.Part(text=p)])])
    time.sleep(6)
    completo = agente.responder(p, [])
    # números da resposta sem RAG que não aparecem nos dados reais (métricas + fatos do dataset)
    referencia = {"metricas": F.METRICAS, "fatos": F.fatos_do_dataset()}
    suspeitos = agente.verificar(puro, referencia, [])
    print("=" * 80, "\nPERGUNTA:", p)
    print("\n[SEM RAG]\n", puro, "\n-> números sem respaldo nos dados:", suspeitos)
    print("\n[AGENTE COMPLETO]  etapas:", " · ".join(completo["etapas"]), "\n", completo["resposta"], flush=True)
    linhas += [f"## {p}\n", "**Sem RAG (Gemini só com a persona):**\n", puro.strip() + "\n",
               f"_Números sem respaldo nos dados: {', '.join(f'{n:g}' for n in suspeitos) or 'nenhum'}_\n",
               f"**Agente completo** (🔧 {' · '.join(completo['etapas'])}):\n", completo["resposta"].strip() + "\n"]
    time.sleep(12)                                       # plano gratuito: 15 chamadas por minuto
Path("testes").mkdir(exist_ok=True)
Path("testes/comparacao_rag.md").write_text("\n".join(linhas), encoding="utf-8")
print("\nSalvo em testes/comparacao_rag.md")
