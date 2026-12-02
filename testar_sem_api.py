"""Testa dados, modelo, RAG e verificação SEM gastar cota do Gemini:  python testar_sem_api.py
Adaptado ao dataset de salários: cada teste tem um assert, e o script termina com "TODOS OS TESTES PASSARAM"."""
import os
os.environ.setdefault("GEMINI_API_KEY", "teste-offline")       # o Gemini não é chamado aqui

import ferramentas as F
from agente import verificar
from recuperacao import RECUPERADOR

conf = F.conferir_transformacao()
print("Conferência da ponte legível -> modelo:", conf)
assert conf["ok"], conf

exemplo = {"pais": "EUA", "area": "Vendas", "titulo": "Sales Manager", "senioridade": "gerente", "setor": "", "ano": "2025"}
print("1. Faltando (sem título e área):", F.faltando({"pais": "Canadá"}))
assert F.faltando({"pais": "Canadá"}) == ["area", "titulo"]

entrada, erros, alertas = F.preparar(exemplo)
print("2. Preparar:", entrada, erros, alertas)
assert not erros and entrada["pais"] == "Estados Unidos" and entrada["senioridade"] == "Gerente"
assert entrada["setor"] == F.NAO_INFORMADO                      # opcional vazio -> padrão + alerta
p = F.prever(entrada)
print("3. Previsão:", p)
assert 10_000 < p["previsao"] < 300_000
c = F.casos_semelhantes(entrada, p["previsao"])
print("4. Casos semelhantes:", {k: v for k, v in c.items() if k != "exemplos"})
assert c["quantidade_de_casos"] >= 5

print("5. Fora da faixa (alerta):", F.preparar({**exemplo, "ano": "2035"})[2])
assert F.preparar({**exemplo, "ano": "2035"})[0]["ano"] == 2026 and any("fora da faixa" in a for a in F.preparar({**exemplo, "ano": "2035"})[2])
print("6. País pequeno (alerta):", F.preparar({**exemplo, "pais": "Brasil"})[2])
assert F.preparar({**exemplo, "pais": "Brasil"})[0]["pais"] == F.OUTROS
print("7. Erro (país inexistente):", F.preparar({**exemplo, "pais": "Marte"})[1])
assert F.preparar({**exemplo, "pais": "Marte"})[1]
print("8. Erro de DOMÍNIO (ano impossível):", F.preparar({**exemplo, "ano": "1500"})[1])
assert F.preparar({**exemplo, "ano": "1500"})[1]
print("9. Erro de DOMÍNIO (título sem texto):", F.preparar({**exemplo, "titulo": "123"})[1])
assert F.preparar({**exemplo, "titulo": "123"})[1]

e = F.estatisticas(F.ALVO, "pais")
print("10. Estatísticas por país (3 primeiros):", e["por_grupo"][:3])
assert e["por_grupo"][0]["pais"] == "Suíça"
e = F.estatisticas(F.ALVO, "area", {"pais": "Canadá", "senioridade": "Sênior"})
print("11. Estatísticas com filtro:", e["filtros_aplicados"], e["vagas_consideradas"], e["por_grupo"][:2])
assert e["filtros_aplicados"] == {"pais": "Canadá", "senioridade": "Sênior"}
e = F.estatisticas(F.ALVO, "", {"pais": "Brasil"})
print("12. Filtro por país pequeno (Brasil -> pais_original):", e["filtros_aplicados"], e["resumo_salario_anual_usd"])
assert e["filtros_aplicados"] == {"pais_original": "Brazil"}

print("13. RAG:")
for pergunta in ["qual variável mais influencia o salário?", "o modelo é confiável?", "por que usaram log?",
                 "qual país paga mais?", "receita de bolo"]:
    achados = RECUPERADOR.buscar(pergunta)
    print("  ", pergunta, "->", [(t["similaridade"], t["trecho"][:60]) for t in achados])
assert RECUPERADOR.buscar("receita de bolo") == []

ok = verificar(f"O R² do modelo é {str(F.METRICAS['r2_teste']).replace('.', ',')} e o MAE é US$ {F.METRICAS['mae_teste']:,.0f}".replace(",", "."),
               {"m": F.METRICAS}, [])
print("14. Verificação OK  :", ok)
falha = verificar("O salário previsto é US$ 999.999", {"previsao_do_modelo": p}, [])
print("15. Verificação FALHA:", falha)
assert falha == [999999.0]
assert F.preparar({**exemplo, "area": "enfermagem"})[0]["area"] == "Saúde"
print("\nTODOS OS TESTES PASSARAM")
